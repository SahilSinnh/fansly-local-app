import webview
import json
import time
import os
import threading
import sys

AUTH_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "auth.json")

class AuthManager:
    def __init__(self):
        self.window = None
        self.auth_captured = False

    def check_local_storage(self):
        print("[AUTH] Waiting for user to log in...")
        while not self.auth_captured:
            time.sleep(2)
            if not self.window:
                continue
                
            try:
                # Inject JS to get the session_active_session and User-Agent
                js_code = """
                (function() {
                    let session = localStorage.getItem('session_active_session');
                    let ua = navigator.userAgent;
                    return {session: session, ua: ua};
                })();
                """
                result = self.window.evaluate_js(js_code)
                
                if result and result.get('session'):
                    session_data = json.loads(result['session'])
                    token = session_data.get('token')
                    user_agent = result.get('ua')
                    
                    if token:
                        auth_data = {
                            "Authorization": token,
                            "User-Agent": user_agent
                        }
                        # Save to file
                        os.makedirs(os.path.dirname(AUTH_FILE), exist_ok=True)
                        with open(AUTH_FILE, "w", encoding="utf-8") as f:
                            json.dump(auth_data, f, indent=4)
                            
                        print(f"[AUTH] Successfully captured auth token: {token[:10]}...")
                        self.auth_captured = True
                        
                        # Give a small delay for UI updates then close
                        time.sleep(1)
                        self.window.destroy()
                        break
            except Exception as e:
                # evaluate_js might fail if page is not fully loaded or window closed
                pass

def capture_auth():
    print("[AUTH] Starting Fansly Auth Capture...")
    print("[AUTH] Please log in to Fansly in the window that appears.")
    manager = AuthManager()
    
    # Create window
    manager.window = webview.create_window('Fansly Login - Project Sly', 'https://fansly.com', width=800, height=800)
    
    # Start checking thread
    t = threading.Thread(target=manager.check_local_storage, daemon=True)
    t.start()
    
    # Start webview loop (blocks until window is closed)
    webview.start(gui='qt')
    
    if manager.auth_captured:
        print("[AUTH] Auth capture complete.")
        return True
    else:
        print("[AUTH] Window closed before auth could be captured.")
        return False

if __name__ == "__main__":
    capture_auth()
