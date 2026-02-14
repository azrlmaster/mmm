import os
import requests
from flask import current_app
from werkzeug.utils import secure_filename
import uuid

def download_image(url, folder):
    if not url:
        return None

    try:
        response = requests.get(url, stream=True, timeout=10)
        if response.status_code == 200:
            # Check content type
            content_type = response.headers.get('content-type', '')
            if 'image' not in content_type:
                return None

            ext = content_type.split('/')[-1]
            if ext not in ['jpeg', 'jpg', 'png', 'gif']:
                ext = 'jpg' # fallback

            filename = f"{uuid.uuid4().hex}.{ext}"
            upload_path = os.path.join(current_app.root_path, 'static/uploads', folder)
            os.makedirs(upload_path, exist_ok=True)

            filepath = os.path.join(upload_path, filename)
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(1024):
                    f.write(chunk)

            return f"uploads/{folder}/{filename}"
    except Exception as e:
        print(f"Error downloading image: {e}")
        return None

    return None
