document.addEventListener('DOMContentLoaded', () => {
    const fetchBtn = document.getElementById('fetchBtn');
    const usernameInput = document.getElementById('usernameInput');
    const timeline = document.getElementById('timeline');
    const loader = document.getElementById('loader');

    const postTemplate = document.getElementById('postTemplate');
    const mediaImageTemplate = document.getElementById('mediaImageTemplate');
    const mediaVideoTemplate = document.getElementById('mediaVideoTemplate');

    // Make JS api functions exposed globally for the HTML UI
    window.downloadMedia = async (mediaJsonStr) => {
        try {
            const media = JSON.parse(mediaJsonStr);
            console.log("Triggering download for:", media.media_id);
            if (window.pywebview && window.pywebview.api) {
                // Call python backend
                const result = await window.pywebview.api.download_media(media);
                if (result.success) {
                    alert(`Downloaded successfully to: ${result.path}`);
                } else {
                    alert(`Download failed: ${result.error}`);
                }
            } else {
                alert("pywebview API not available. Cannot download.");
            }
        } catch (e) {
            console.error(e);
            alert("Error parsing media data for download.");
        }
    };

    fetchBtn.addEventListener('click', async () => {
        const username = usernameInput.value.trim();
        if (!username) return;

        timeline.innerHTML = '';
        loader.classList.remove('hidden');
        fetchBtn.disabled = true;

        try {
            // Check if we are running in pywebview
            let posts = [];
            if (window.pywebview && window.pywebview.api) {
                posts = await window.pywebview.api.fetch_timeline(username);
            } else {
                console.warn("pywebview not detected. Fetching test data if available.");
                // Fallback for local testing (will usually fail due to CORS if fetching directly)
                posts = [];
            }
            
            renderTimeline(posts);
        } catch (err) {
            console.error("Error fetching timeline:", err);
            timeline.innerHTML = `<div style="color: red; padding: 20px;">Error fetching timeline. Check console.</div>`;
        } finally {
            loader.classList.add('hidden');
            fetchBtn.disabled = false;
        }
    });

    function renderTimeline(posts) {
        if (!posts || posts.length === 0) {
            timeline.innerHTML = `<div style="padding: 20px; color: var(--text-secondary); text-align: center;">No posts found.</div>`;
            return;
        }

        const fragment = document.createDocumentFragment();

        posts.forEach(post => {
            const clone = postTemplate.content.cloneNode(true);
            
            // Format date
            const dateObj = new Date(post.date);
            clone.querySelector('.post-date').textContent = dateObj.toLocaleString();
            
            // Content
            clone.querySelector('.post-content').textContent = post.text;

            // Media
            const mediaGrid = clone.querySelector('.post-media-grid');
            if (post.media_list && post.media_list.length > 0) {
                post.media_list.forEach(media => {
                    const mediaNode = renderMedia(media);
                    mediaGrid.appendChild(mediaNode);
                });
            }

            fragment.appendChild(clone);
        });

        timeline.appendChild(fragment);
    }

    function renderMedia(media) {
        let clone;
        const mediaJsonStr = JSON.stringify(media).replace(/'/g, "&#39;"); // Safe for injection

        if (media.media_type === 'video') {
            clone = mediaVideoTemplate.content.cloneNode(true);
            const video = clone.querySelector('video');
            
            if (media.preview_url) {
                video.poster = media.preview_url;
            }

            // HLS Setup
            if (media.stream_url && media.stream_url.includes('.m3u8')) {
                if (Hls.isSupported()) {
                    const hls = new Hls({
                        xhrSetup: function(xhr, url) {
                            // If we need to inject cookies or auth headers, we can do it here.
                            // But usually CloudFront params are in the query string or URL directly.
                            // If the URL requires cookies from media.cloudfront_cookies, we would need a proxy
                            // However, Fansly usually embeds the signature in the URL or relies on the browser's session.
                            // We will just let HLS.js fetch it.
                        }
                    });
                    
                    // Construct URL with query params if needed
                    let finalUrl = media.stream_url;
                    
                    // Many times the signature needs to be passed via query params if cookies fail
                    const cf = media.cloudfront_cookies;
                    if (cf && cf['CloudFront-Key-Pair-Id']) {
                        const separator = finalUrl.includes('?') ? '&' : '?';
                        finalUrl += `${separator}Key-Pair-Id=${cf['CloudFront-Key-Pair-Id']}&Signature=${cf['CloudFront-Signature']}&Policy=${cf['CloudFront-Policy']}`;
                    }

                    hls.loadSource(finalUrl);
                    hls.attachMedia(video);
                } else if (video.canPlayType('application/vnd.apple.mpegurl')) {
                    // Native Safari support
                    video.src = media.stream_url;
                }
            }
        } else {
            clone = mediaImageTemplate.content.cloneNode(true);
            const img = clone.querySelector('img');
            img.src = media.stream_url || media.preview_url || '';
        }

        // Setup Download button
        const downloadBtn = clone.querySelector('.download-btn');
        downloadBtn.onclick = () => window.downloadMedia(JSON.stringify(media));

        return clone;
    }
});
