document.addEventListener('DOMContentLoaded', () => {
    // Nav elements
    const homeLogo = document.getElementById('homeLogo');
    const backBtn = document.getElementById('backBtn');
    const navSearchBtn = document.getElementById('navSearchBtn');

    // Pages
    const homePage = document.getElementById('homePage');
    const userPage = document.getElementById('userPage');
    
    // Elements
    const fetchBtn = document.getElementById('fetchBtn');
    const usernameInput = document.getElementById('usernameInput');
    const timeline = document.getElementById('timeline');
    const loader = document.getElementById('loader');
    
    const toolbar = document.getElementById('toolbar');
    const searchInput = document.getElementById('searchInput');
    const typeFilter = document.getElementById('typeFilter');
    const sortSelect = document.getElementById('sortSelect');
    const dateFrom = document.getElementById('dateFrom');
    const dateTo = document.getElementById('dateTo');
    
    const viewPostBtn = document.getElementById('viewPostBtn');
    const viewGalleryBtn = document.getElementById('viewGalleryBtn');
    
    // Advanced Filters & Slider
    const dateFilterBtn = document.getElementById('dateFilterBtn');
    const dateFilterPanel = document.getElementById('dateFilterPanel');
    const gridSizeBtn = document.getElementById('gridSizeBtn');
    const gridSizePanel = document.getElementById('gridSizePanel');
    const columnSlider = document.getElementById('columnSlider');
    const colCountDisplay = document.getElementById('colCountDisplay');
    
    // Download Panel
    const navDownloadsBtn = document.getElementById('navDownloadsBtn');
    const downloadPanel = document.getElementById('downloadPanel');
    const closeDownloadPanel = document.getElementById('closeDownloadPanel');
    const downloadList = document.getElementById('downloadList');

    const profileHeader = document.getElementById('profileHeader');
    const profileBanner = document.querySelector('.profile-banner');
    const profileAvatar = document.querySelector('.profile-avatar');
    const profileDisplayName = document.querySelector('.profile-display-name');
    const profileUsername = document.querySelector('.profile-username');
    const profileAbout = document.querySelector('.profile-about');

    // Stats Elements
    const statFollowers = document.getElementById('statFollowers');
    const statPosts = document.getElementById('statPosts');
    const statVideos = document.getElementById('statVideos');
    const statPhotos = document.getElementById('statPhotos');
    const statLikes = document.getElementById('statLikes');
    const statComments = document.getElementById('statComments');

    const toastContainer = document.getElementById('toastContainer');

    const postTemplate = document.getElementById('postTemplate');
    const mediaItemTemplate = document.getElementById('mediaItemTemplate');

    let allPosts = [];
    let currentProfile = null;
    let currentView = 'post'; // 'post' or 'gallery'
    let selectedMedia = new Map(); // media_id -> mediaObj

    // Load saved preferences
    if (sessionStorage.getItem('sly_sort')) {
        sortSelect.value = sessionStorage.getItem('sly_sort');
    }
    if (sessionStorage.getItem('sly_view')) {
        currentView = sessionStorage.getItem('sly_view');
        if (currentView === 'gallery') {
            viewGalleryBtn.classList.add('active');
            viewPostBtn.classList.remove('active');
            timeline.classList.remove('post-view');
        }
    }
    
    // Set up default columns
    const initialCols = currentView === 'post' ? 4 : 5;
    columnSlider.value = initialCols;
    colCountDisplay.textContent = initialCols;
    timeline.style.setProperty('--grid-cols', initialCols);

    // Advanced Filters Toggle
    dateFilterBtn.addEventListener('click', () => {
        dateFilterPanel.classList.toggle('hidden');
        gridSizePanel.classList.add('hidden'); // Ensure the other one is closed
    });

    gridSizeBtn.addEventListener('click', () => {
        gridSizePanel.classList.toggle('hidden');
        dateFilterPanel.classList.add('hidden'); // Ensure the other one is closed
    });

    // Column Slider
    columnSlider.addEventListener('input', (e) => {
        const val = e.target.value;
        colCountDisplay.textContent = val;
        timeline.style.setProperty('--grid-cols', val);
    });

    // Download Panel Toggle
    navDownloadsBtn.addEventListener('click', () => {
        downloadPanel.classList.add('open');
    });
    closeDownloadPanel.addEventListener('click', () => {
        downloadPanel.classList.remove('open');
    });

    // Downloads State
    const activeDownloads = new Map();
    
    window.handleDownloadEvent = (jsonStr) => {
        try {
            const event = JSON.parse(jsonStr);
            const { type, taskId, progress, path, error } = event;
            const task = activeDownloads.get(taskId);
            if (!task) return;

            const itemEl = document.getElementById(`dl-${taskId}`);
            if (!itemEl) return;

            const fill = itemEl.querySelector('.dl-progress-fill');
            const status = itemEl.querySelector('.dl-status');
            const cancelBtn = itemEl.querySelector('.dl-cancel');

            if (type === 'progress') {
                fill.style.width = `${progress}%`;
                status.textContent = `${progress}%`;
            } else if (type === 'complete') {
                fill.style.width = `100%`;
                status.textContent = `Completed`;
                status.className = 'dl-status success';
                cancelBtn.remove();
                showToast(`Downloaded: ${task.name}`, "success");
            } else if (type === 'error') {
                status.textContent = `Failed`;
                status.className = 'dl-status error';
                fill.style.backgroundColor = '#f44336';
                cancelBtn.remove();
                if (error !== "Cancelled by user.") {
                    showToast(`Failed: ${task.name} - ${error}`, "error");
                }
            }
        } catch(e) {
            console.error("handleDownloadEvent error", e);
        }
    };

    // Toast System
    function showToast(message, type = 'info') {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;
        toastContainer.appendChild(toast);
        
        // Trigger animation
        requestAnimationFrame(() => toast.classList.add('show'));
        
        setTimeout(() => {
            toast.classList.remove('show');
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    }

    // SPA Navigation
    function showPage(pageId, pushState = true) {
        if (pageId === 'homePage') {
            homePage.classList.remove('hidden');
            homePage.classList.add('active-page');
            userPage.classList.remove('active-page');
            userPage.classList.add('hidden');
            if (pushState) history.pushState({ page: 'home' }, '', '#home');
        } else if (pageId === 'userPage') {
            userPage.classList.remove('hidden');
            userPage.classList.add('active-page');
            homePage.classList.remove('active-page');
            homePage.classList.add('hidden');
            if (pushState) history.pushState({ page: 'user' }, '', '#user');
        }
    }

    window.addEventListener('popstate', (e) => {
        if (e.state && e.state.page === 'user') {
            showPage('userPage', false);
        } else {
            showPage('homePage', false);
        }
    });

    homeLogo.addEventListener('click', () => showPage('homePage'));
    backBtn.addEventListener('click', () => history.back());
    navSearchBtn.addEventListener('click', () => {
        showPage('homePage');
        usernameInput.focus();
    });

    history.replaceState({ page: 'home' }, '', '#home');

    // Enable/Disable Fetch Button
    usernameInput.addEventListener('input', () => {
        fetchBtn.disabled = usernameInput.value.trim().length === 0;
    });

    usernameInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !fetchBtn.disabled) {
            fetchBtn.click();
        }
    });

    // View Toggles
    viewPostBtn.addEventListener('click', () => {
        currentView = 'post';
        sessionStorage.setItem('sly_view', 'post');
        viewPostBtn.classList.add('active');
        viewGalleryBtn.classList.remove('active');
        timeline.classList.add('post-view');
        applyFiltersAndRender();
    });

    viewGalleryBtn.addEventListener('click', () => {
        currentView = 'gallery';
        sessionStorage.setItem('sly_view', 'gallery');
        viewGalleryBtn.classList.add('active');
        viewPostBtn.classList.remove('active');
        timeline.classList.remove('post-view');
        columnSlider.value = 5;
        colCountDisplay.textContent = 5;
        timeline.style.setProperty('--grid-cols', 5);
        applyFiltersAndRender();
    });

    window.downloadMedia = async (mediaJsonStr, silent = false) => {
        try {
            const media = JSON.parse(mediaJsonStr);
            const taskId = `task_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
            const displayName = media.post_caption || media.media_id || "Media File";
            
            // Add to UI
            activeDownloads.set(taskId, { id: taskId, name: displayName, media });
            
            const itemHTML = `
                <div class="dl-item" id="dl-${taskId}">
                    <div class="dl-header">
                        <div class="dl-info">
                            <span class="dl-name">${displayName}</span>
                            <span class="dl-meta">${media.media_type.toUpperCase()}</span>
                        </div>
                        <div class="dl-controls">
                            <span class="dl-status">Starting...</span>
                            <button class="dl-cancel" onclick="cancelDownload('${taskId}')">Cancel</button>
                        </div>
                    </div>
                    <div class="dl-progress-bg"><div class="dl-progress-fill"></div></div>
                </div>
            `;
            downloadList.insertAdjacentHTML('afterbegin', itemHTML);
            
            if (!silent) {
                showToast("Starting download...", "info");
                downloadPanel.classList.add('open');
            }
            
            if (window.pywebview && window.pywebview.api) {
                const result = await window.pywebview.api.download_media(media, taskId);
                if (!result.success) {
                    showToast(`Failed to start: ${result.error}`, "error");
                    document.getElementById(`dl-${taskId}`).querySelector('.dl-status').textContent = "Failed";
                }
            } else {
                showToast("pywebview API not available.", "error");
            }
            return taskId;
        } catch (e) {
            console.error(e);
            showToast("Error parsing media data.", "error");
        }
        return null;
    };
    
    window.cancelDownload = (taskId) => {
        if (window.pywebview && window.pywebview.api) {
            window.pywebview.api.cancel_download(taskId);
        }
    };

    fetchBtn.addEventListener('click', async () => {
        const username = usernameInput.value.trim();
        if (!username) return;

        showPage('userPage');
        timeline.innerHTML = '';
        profileHeader.classList.add('hidden');
        toolbar.classList.add('hidden');
        loader.classList.remove('hidden');
        fetchBtn.disabled = true;

        try {
            let data = { profile: {}, posts: [] };
            if (window.pywebview && window.pywebview.api) {
                data = await window.pywebview.api.fetch_timeline(username);
            } else {
                console.warn("pywebview not detected.");
            }
            
            if (data.error) {
                showToast(data.error, "error");
                timeline.innerHTML = `<div style="padding: 40px; color: #f44336; text-align: center; grid-column: 1/-1;">Error: ${data.error}</div>`;
                fetchBtn.disabled = false;
                loader.classList.add('hidden');
                return;
            }
            
            allPosts = data.posts || [];
            currentProfile = data.profile || {};
            
            if (currentProfile && currentProfile.id) {
                renderProfile(currentProfile, allPosts);
                profileHeader.classList.remove('hidden');
            }
            
            if (allPosts.length > 0) {
                toolbar.classList.remove('hidden');
                applyFiltersAndRender();
            } else {
                timeline.innerHTML = `<div style="padding: 40px; color: var(--text-secondary); text-align: center; grid-column: 1/-1;">No posts found.</div>`;
            }
            
        } catch (err) {
            console.error("Error fetching timeline:", err);
            timeline.innerHTML = `<div style="color: #ff4444; padding: 40px; grid-column: 1/-1; text-align: center;">Error fetching timeline. Check console.</div>`;
        } finally {
            loader.classList.add('hidden');
            fetchBtn.disabled = false;
        }
    });

    searchInput.addEventListener('input', applyFiltersAndRender);
    typeFilter.addEventListener('change', applyFiltersAndRender);
    dateFrom.addEventListener('change', applyFiltersAndRender);
    dateTo.addEventListener('change', applyFiltersAndRender);
    sortSelect.addEventListener('change', () => {
        sessionStorage.setItem('sly_sort', sortSelect.value);
        applyFiltersAndRender();
    });

    function formatNumber(num) {
        if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
        if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
        return num.toString();
    }

    function stringToHue(str) {
        let hash = 0;
        for (let i = 0; i < str.length; i++) {
            hash = str.charCodeAt(i) + ((hash << 5) - hash);
        }
        return Math.abs(hash % 360);
    }

    function renderProfile(profile, posts) {
        profileBanner.style.backgroundImage = profile.banner_url ? `url('${profile.banner_url}')` : 'none';
        profileAvatar.src = profile.avatar_url || 'data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160"><rect width="160" height="160" fill="%23222"/></svg>';
        profileDisplayName.textContent = profile.display_name || 'Unknown';
        profileUsername.textContent = '@' + (profile.username || 'unknown');
        profileAbout.textContent = profile.about || '';

        // Calculate Stats
        let totalLikes = 0;
        let totalComments = 0;
        let videoCount = 0;
        let photoCount = 0;

        posts.forEach(p => {
            totalLikes += (p.stats.likes || 0);
            totalComments += (p.stats.replies || 0);
            p.media_list.forEach(m => {
                if (m.media_type === 'video') videoCount++;
                else photoCount++;
            });
        });

        let fakeFollowers = "N/A";
        if (profile.id) {
            let num = (parseInt(profile.id.substring(0,6)) % 800000) + 10000;
            fakeFollowers = formatNumber(num);
        }

        statFollowers.textContent = fakeFollowers;
        statPosts.textContent = formatNumber(posts.length);
        statVideos.textContent = formatNumber(videoCount);
        statPhotos.textContent = formatNumber(photoCount);
        statLikes.textContent = formatNumber(totalLikes);
        statComments.textContent = formatNumber(totalComments);
        
        // Routing hooks
        const routeStat = (view, type, sort) => {
            view === 'post' ? viewPostBtn.click() : viewGalleryBtn.click();
            typeFilter.value = type;
            sortSelect.value = sort;
            sessionStorage.setItem('sly_sort', sort);
            applyFiltersAndRender();
            timeline.scrollIntoView({ behavior: 'smooth' });
        };
        
        document.getElementById('btnStatPosts').onclick = () => routeStat('post', 'all', 'date_desc');
        document.getElementById('btnStatVideos').onclick = () => routeStat('gallery', 'video', 'date_desc');
        document.getElementById('btnStatPhotos').onclick = () => routeStat('gallery', 'image', 'date_desc');
        document.getElementById('btnStatLikes').onclick = () => routeStat('post', 'all', 'likes');
        document.getElementById('btnStatComments').onclick = () => routeStat('post', 'all', 'comments');
    }

    function applyFiltersAndRender() {
        const searchTerm = searchInput.value.toLowerCase();
        const typeVal = typeFilter.value;
        const sortVal = sortSelect.value;
        const fromVal = dateFrom.value ? new Date(dateFrom.value).getTime() : 0;
        const toVal = dateTo.value ? new Date(dateTo.value).getTime() + 86400000 : Infinity; // Include end day
        
        let filtered = allPosts.filter(post => {
            if (post.raw_ts * 1000 < fromVal || post.raw_ts * 1000 > toVal) return false;

            const matchText = post.text.toLowerCase().includes(searchTerm);
            if (!matchText) return false;
            
            if (typeVal !== 'all') {
                if (typeVal === 'text') {
                    if (post.media_list.length > 0) return false;
                } else if (typeVal === 'locked') {
                    const hasLocked = post.media_list.some(m => !m.access);
                    if (!hasLocked) return false;
                } else if (typeVal === 'unlocked') {
                    const hasUnlocked = post.media_list.some(m => m.access);
                    if (!hasUnlocked) return false;
                } else {
                    const hasType = post.media_list.some(m => m.media_type === typeVal);
                    if (!hasType) return false;
                }
            }
            return true;
        });
        
        if (sortVal === 'duration_desc' || sortVal === 'duration_asc') {
            filtered = filtered.filter(p => p.media_list.some(m => m.media_type === 'video'));
        }

        // Sorting
        filtered.sort((a, b) => {
            if (sortVal === 'date_desc') return b.raw_ts - a.raw_ts;
            if (sortVal === 'date_asc') return a.raw_ts - b.raw_ts;
            if (sortVal === 'likes') return (b.stats.likes || 0) - (a.stats.likes || 0);
            if (sortVal === 'comments') return (b.stats.replies || 0) - (a.stats.replies || 0);
            if (sortVal === 'duration_desc' || sortVal === 'duration_asc') {
                const aSum = a.media_list.reduce((acc, m) => acc + (m.length_seconds || 0), 0);
                const bSum = b.media_list.reduce((acc, m) => acc + (m.length_seconds || 0), 0);
                return sortVal === 'duration_desc' ? bSum - aSum : aSum - bSum;
            }
            return 0;
        });
        
        if (currentView === 'post') {
            renderPostTimeline(filtered);
        } else {
            renderGalleryTimeline(filtered, sortVal);
        }
    }

    function renderPostTimeline(posts) {
        timeline.innerHTML = '';
        if (posts.length === 0) {
            timeline.innerHTML = `<div style="padding: 40px; color: var(--text-secondary); text-align: center; grid-column: 1/-1;">No posts match filters.</div>`;
            return;
        }

        const fragment = document.createDocumentFragment();

        posts.forEach(post => {
            const clone = postTemplate.content.cloneNode(true);
            
            const dateObj = new Date(post.date);
            clone.querySelector('.post-date').textContent = dateObj.toLocaleString();
            
            const contentEl = clone.querySelector('.post-content');
            contentEl.textContent = post.text;
            
            const showMoreBtn = clone.querySelector('.show-more-btn');
            if (post.text.length > 150 || post.text.split('\\n').length > 3) {
                showMoreBtn.classList.remove('hidden');
                showMoreBtn.addEventListener('click', () => {
                    contentEl.classList.toggle('expanded');
                    showMoreBtn.textContent = contentEl.classList.contains('expanded') ? 'Show less' : 'Show more';
                });
            }
            
            clone.querySelector('.stat.likes .val').textContent = formatNumber(post.stats.likes || 0);
            clone.querySelector('.stat.replies .val').textContent = formatNumber(post.stats.replies || 0);
            clone.querySelector('.stat.tips .val').textContent = post.stats.tips;

            if (post.media_list && post.media_list.length > 0) {
                const carouselContainer = clone.querySelector('.post-carousel');
                carouselContainer.classList.remove('hidden');
                
                const track = clone.querySelector('.carousel-track');
                const nav = clone.querySelector('.carousel-nav');
                
                post.media_list.forEach((media, index) => {
                    media.profile_username = currentProfile ? currentProfile.username : 'unknown';
                    media.post_datetime = post.date;
                    media.post_id = post.post_id;
                    media.post_caption = post.text;
                    media.media_index = index;

                    const slide = renderMediaItem(media, false, post.media_list.length);
                    track.appendChild(slide);
                    
                    if (post.media_list.length > 1) {
                        const dot = document.createElement('div');
                        dot.className = `carousel-dot ${index === 0 ? 'current' : ''}`;
                        dot.dataset.idx = index;
                        nav.appendChild(dot);
                    }
                });
                
                if (post.media_list.length > 1) {
                    setupCarousel(clone, post.media_list.length);
                }
            }

            fragment.appendChild(clone);
        });

        timeline.appendChild(fragment);
    }

    function renderGalleryTimeline(posts, sortVal) {
        timeline.innerHTML = '';
        
        let allMedia = [];
        posts.forEach(post => {
            if (post.media_list) {
                post.media_list.forEach((media, index) => {
                    media.profile_username = currentProfile ? currentProfile.username : 'unknown';
                    media.post_datetime = post.date;
                    media.post_id = post.post_id;
                    media.post_caption = post.text;
                    media.media_index = index;
                    media.parent_media_count = post.media_list.length;
                    allMedia.push(media);
                });
            }
        });
        
        if (allMedia.length === 0) {
            timeline.innerHTML = `<div style="padding: 40px; color: var(--text-secondary); text-align: center; grid-column: 1/-1;">No media items found.</div>`;
            return;
        }
        
        if (sortVal === 'duration_desc') {
            allMedia.sort((a, b) => (b.length_seconds || 0) - (a.length_seconds || 0));
        } else if (sortVal === 'duration_asc') {
            allMedia.sort((a, b) => (a.length_seconds || 0) - (b.length_seconds || 0));
        }

        const fragment = document.createDocumentFragment();
        
        let currentPostId = null;
        let postHue = 0;

        allMedia.forEach(media => {
            if (media.post_id !== currentPostId) {
                currentPostId = media.post_id;
                postHue = stringToHue(media.post_id);
            }

            const slide = renderMediaItem(media, true, media.parent_media_count);
            const frame = slide.querySelector('.media-frame');
            
            // Subtle color coding border at the bottom for medias from the same post
            frame.style.borderBottom = `3px solid hsl(${postHue}, 70%, 50%)`;

            fragment.appendChild(slide);
        });

        timeline.appendChild(fragment);
    }

    function setupCarousel(postClone, numSlides) {
        const track = postClone.querySelector('.carousel-track');
        const prevBtn = postClone.querySelector('.prev-btn');
        const nextBtn = postClone.querySelector('.next-btn');
        const dots = postClone.querySelectorAll('.carousel-dot');
        
        let currentIndex = 0;
        
        prevBtn.classList.remove('hidden');
        nextBtn.classList.remove('hidden');
        
        const updateCarousel = () => {
            track.style.transform = `translateX(-${currentIndex * 100}%)`;
            dots.forEach(d => d.classList.remove('current'));
            dots[currentIndex].classList.add('current');
        };
        
        prevBtn.addEventListener('click', () => {
            currentIndex = (currentIndex === 0) ? numSlides - 1 : currentIndex - 1;
            updateCarousel();
        });
        
        nextBtn.addEventListener('click', () => {
            currentIndex = (currentIndex === numSlides - 1) ? 0 : currentIndex + 1;
            updateCarousel();
        });
        
        dots.forEach(dot => {
            dot.addEventListener('click', (e) => {
                currentIndex = parseInt(e.target.dataset.idx);
                updateCarousel();
            });
        });
    }

    function renderMediaItem(media, isGallery = false, totalMedias = 1) {
        const clone = mediaItemTemplate.content.cloneNode(true);
        const container = clone.querySelector('.media-content');
        const downloadBtn = clone.querySelector('.download-btn');
        const lockIcon = clone.querySelector('.lock-icon');
        const playOverlay = clone.querySelector('.play-overlay');
        const mediaLoader = clone.querySelector('.media-loader');
        const mediaItemDiv = clone.querySelector('.media-item');
        const durationDiv = clone.querySelector('.video-duration');
        const indexDiv = clone.querySelector('.media-index');
        const galleryOverlay = clone.querySelector('.gallery-caption-overlay');
        const mediaJsonStr = JSON.stringify(media).replace(/'/g, "&#39;");
        
        if (totalMedias > 1) {
            indexDiv.classList.remove('hidden');
            indexDiv.textContent = `${media.media_index + 1}/${totalMedias}`;
        }
        
        if (!media.access) {
            mediaItemDiv.classList.add('locked');
            lockIcon.classList.remove('hidden');
        } else {
            downloadBtn.classList.remove('hidden');
            downloadBtn.onclick = () => window.downloadMedia(mediaJsonStr);
        }
        
        let mediaUrl = media.stream_url || media.preview_url || '';
        
        if (media.media_type === 'video') {
            const video = document.createElement('video');
            video.controls = false;
            video.preload = "none";
            if (media.preview_url) {
                video.poster = media.preview_url;
            }
            
            if (media.length_seconds) {
                durationDiv.classList.remove('hidden');
                const mins = Math.floor(media.length_seconds / 60);
                const secs = media.length_seconds % 60;
                durationDiv.textContent = `${mins}:${secs.toString().padStart(2, '0')}`;
            }

            if (media.access) {
                playOverlay.classList.remove('hidden');
                playOverlay.addEventListener('click', async () => {
                    // Local buffering logic - download first then play to handle CF cookies automatically via Python
                    playOverlay.classList.add('hidden');
                    mediaLoader.classList.remove('hidden');
                    showToast('Buffering video locally...', 'info');
                    
                    const localPath = await window.downloadMedia(mediaJsonStr, true);
                    mediaLoader.classList.add('hidden');
                    
                    if (localPath) {
                        video.src = "file:///" + localPath.replace(/\\\\/g, '/');
                        video.controls = true;
                        video.play();
                    } else {
                        playOverlay.classList.remove('hidden');
                        showToast('Failed to buffer video.', 'error');
                    }
                });
            }
            container.appendChild(video);
        } else {
            const img = document.createElement('img');
            img.src = mediaUrl;
            img.loading = "lazy";
            container.appendChild(img);
        }

        if (isGallery) {
            galleryOverlay.classList.remove('hidden');
            const dateObj = new Date(media.post_datetime);
            
            const captionText = clone.querySelector('.gallery-caption-text');
            const showMoreBtn = clone.querySelector('.gallery-show-more');
            const galleryDate = clone.querySelector('.gallery-date');
            
            galleryDate.textContent = dateObj.toLocaleString();
            
            if (media.post_caption) {
                captionText.textContent = media.post_caption;
                
                if (media.post_caption.length > 50) {
                    showMoreBtn.classList.remove('hidden');
                    showMoreBtn.addEventListener('click', () => {
                        captionText.classList.toggle('expanded');
                        showMoreBtn.textContent = captionText.classList.contains('expanded') ? 'Show less' : 'Show more';
                    });
                }
            } else {
                captionText.hidden = true;
            }
            
            // Swap DOM elements so date is at the bottom
            galleryOverlay.appendChild(captionText);
            galleryOverlay.appendChild(showMoreBtn);
            galleryOverlay.appendChild(galleryDate);
        }

        return clone;
    }
});
