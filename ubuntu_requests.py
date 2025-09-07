import requests
import os
import hashlib
from urllib.parse import urlparse

def main():
    print("Ubuntu Image Fetcher")
    print("In the spirit of Ubuntu: 'I am because we are'\n")
    
    # Create directory for images
    os.makedirs("Fetched_Images", exist_ok=True)
    
    # Get multiple URLs from user
    print("Enter image URLs (one per line, empty line to finish):")
    urls = []
    while True:
        url = input().strip()
        if not url:
            break
        urls.append(url)
    
    if not urls:
        print("No URLs provided.")
        return
    
    successful_downloads = 0
    
    for url in urls:
        try:
            # Set a user agent to identify ourselves
            headers = {'User-Agent': 'UbuntuImageFetcher/1.0'}
            
            # Fetch the image with timeout
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()  # Check for HTTP errors
            
            # Safety check: verify it's an image
            content_type = response.headers.get('content-type', '')
            if not content_type.startswith('image/'):
                print(f"Skipping {url}: Not an image (Content-Type: {content_type})")
                continue
            
            # Safety check: reasonable file size
            content_length = response.headers.get('content-length')
            if content_length and int(content_length) > 10 * 1024 * 1024:  # 10MB limit
                print(f"Skipping {url}: File too large ({int(content_length)/1024/1024:.1f}MB)")
                continue
            
            # Generate filename from URL or use default
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path)
            if not filename:
                filename = "downloaded_image.jpg"
            
            filepath = os.path.join("Fetched_Images", filename)
            
            # Check for duplicate by content hash
            content_hash = hashlib.md5(response.content).hexdigest()
            duplicate_found = False
            
            # Compare with existing files
            for existing_file in os.listdir("Fetched_Images"):
                existing_path = os.path.join("Fetched_Images", existing_file)
                if os.path.isfile(existing_path):
                    with open(existing_path, 'rb') as f:
                        existing_hash = hashlib.md5(f.read()).hexdigest()
                    if existing_hash == content_hash:
                        print(f"Skipping {url}: Duplicate of {existing_file}")
                        duplicate_found = True
                        break
            
            if duplicate_found:
                continue
            
            # Save the image
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            print(f"✓ Downloaded: {filename}")
            successful_downloads += 1
            
        except requests.exceptions.RequestException as e:
            print(f"✗ Failed to download {url}: {e}")
        except Exception as e:
            print(f"✗ Error processing {url}: {e}")
    
    print(f"\nDownload complete. {successful_downloads} image(s) added.")
    print("Community enriched through sharing.")

if __name__ == "__main__":
    main()