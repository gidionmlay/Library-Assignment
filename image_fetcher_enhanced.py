import requests
import os
import hashlib
from urllib.parse import urlparse

# Security: Allowed image MIME types
ALLOWED_IMAGE_TYPES = {
    'image/jpeg', 'image/jpg', 'image/png', 'image/gif',
    'image/webp', 'image/bmp', 'image/svg+xml'
}

# Security: Maximum file size (10 MB)
MAX_FILE_SIZE = 10 * 1024 * 1024

def calculate_file_hash(content):
    """Calculate SHA-256 hash of file content for duplicate detection."""
    return hashlib.sha256(content).hexdigest()

def get_existing_hashes(directory):
    """Get hashes of all existing files in the directory."""
    hashes = {}
    if not os.path.exists(directory):
        return hashes

    for filename in os.listdir(directory):
        filepath = os.path.join(directory, filename)
        if os.path.isfile(filepath):
            try:
                with open(filepath, 'rb') as f:
                    file_hash = calculate_file_hash(f.read())
                    hashes[file_hash] = filename
            except Exception:
                continue
    return hashes

def validate_url(url):
    """Basic URL validation for security."""
    parsed = urlparse(url)
    # Only allow http and https schemes
    if parsed.scheme not in ['http', 'https']:
        raise ValueError("Only HTTP and HTTPS URLs are allowed")
    return True

def fetch_image(url, directory="Fetched_Images", existing_hashes=None):
    """
    Fetch a single image from a URL with security precautions.

    Args:
        url: The image URL to fetch
        directory: Directory to save the image
        existing_hashes: Dictionary of existing file hashes for duplicate detection

    Returns:
        tuple: (success: bool, message: str, file_hash: str or None)
    """
    if existing_hashes is None:
        existing_hashes = {}

    try:
        # Security: Validate URL scheme
        validate_url(url)

        # Fetch the image with security headers
        # User-Agent helps identify our bot respectfully
        headers = {
            'User-Agent': 'Ubuntu-Image-Fetcher/1.0 (Educational Tool)'
        }

        # Use stream=True to check headers before downloading full content
        response = requests.get(url, timeout=10, headers=headers, stream=True)
        response.raise_for_status()

        # Security: Check Content-Type header
        content_type = response.headers.get('Content-Type', '').lower()
        if not any(img_type in content_type for img_type in ALLOWED_IMAGE_TYPES):
            return False, f"Invalid content type: {content_type}. Expected an image.", None

        # Security: Check Content-Length header if available
        content_length = response.headers.get('Content-Length')
        if content_length and int(content_length) > MAX_FILE_SIZE:
            return False, f"File too large: {int(content_length)} bytes (max: {MAX_FILE_SIZE} bytes)", None

        # Download the content
        content = response.content

        # Security: Verify actual size after download
        if len(content) > MAX_FILE_SIZE:
            return False, f"File too large: {len(content)} bytes (max: {MAX_FILE_SIZE} bytes)", None

        # Duplicate detection: Calculate hash
        file_hash = calculate_file_hash(content)
        if file_hash in existing_hashes:
            return False, f"Duplicate image detected (same as {existing_hashes[file_hash]})", file_hash

        # Extract filename from URL
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)

        # Generate filename if not available
        if not filename or '.' not in filename:
            # Try to get extension from Content-Type
            extension = content_type.split('/')[-1].split(';')[0]
            if extension in ['jpeg', 'jpg', 'png', 'gif', 'webp', 'bmp']:
                filename = f"image_{file_hash[:8]}.{extension}"
            else:
                filename = f"image_{file_hash[:8]}.jpg"

        # Create directory if it doesn't exist
        os.makedirs(directory, exist_ok=True)

        # Handle filename conflicts
        filepath = os.path.join(directory, filename)
        counter = 1
        base_name, extension = os.path.splitext(filename)
        while os.path.exists(filepath):
            filename = f"{base_name}_{counter}{extension}"
            filepath = os.path.join(directory, filename)
            counter += 1

        # Save the image
        with open(filepath, 'wb') as f:
            f.write(content)

        return True, f"✓ Successfully saved: {filename} ({len(content)} bytes)", file_hash

    except requests.exceptions.Timeout:
        return False, "✗ Connection timeout - server took too long to respond", None
    except requests.exceptions.ConnectionError:
        return False, "✗ Connection error - could not reach server", None
    except requests.exceptions.HTTPError as e:
        return False, f"✗ HTTP error: {e}", None
    except requests.exceptions.RequestException as e:
        return False, f"✗ Request error: {e}", None
    except ValueError as e:
        return False, f"✗ Validation error: {e}", None
    except Exception as e:
        return False, f"✗ Unexpected error: {e}", None

def main():
    print("=" * 60)
    print("Welcome to the Ubuntu Image Fetcher - Enhanced Edition")
    print("A tool for mindfully collecting images from the web")
    print("=" * 60)
    print("\nSecurity features enabled:")
    print("  • Content-type validation")
    print("  • File size limits (10 MB max)")
    print("  • Duplicate detection")
    print("  • URL scheme validation")
    print("=" * 60)

    # Ask if user wants to download multiple URLs
    print("\nWould you like to download:")
    print("1. Single image")
    print("2. Multiple images")
    choice = input("\nEnter your choice (1 or 2): ").strip()

    urls = []

    if choice == "2":
        print("\nEnter URLs (one per line, press Enter twice when done):")
        while True:
            url = input().strip()
            if not url:
                break
            urls.append(url)
    else:
        url = input("\nPlease enter the image URL: ").strip()
        if url:
            urls.append(url)

    if not urls:
        print("✗ No URLs provided.")
        return

    # Get existing file hashes for duplicate detection
    directory = "Fetched_Images"
    existing_hashes = get_existing_hashes(directory)

    print(f"\n{'=' * 60}")
    print(f"Processing {len(urls)} image(s)...")
    print(f"{'=' * 60}\n")

    # Track statistics
    successful = 0
    failed = 0
    duplicates = 0

    # Process each URL
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] Fetching: {url[:60]}...")
        success, message, file_hash = fetch_image(url, directory, existing_hashes)

        print(f"    {message}")

        if success:
            successful += 1
            # Add to existing hashes to prevent duplicates within this batch
            existing_hashes[file_hash] = message.split(': ')[1].split(' (')[0]
        elif "Duplicate" in message:
            duplicates += 1
        else:
            failed += 1

        print()

    # Summary
    print(f"{'=' * 60}")
    print("Summary:")
    print(f"  ✓ Successfully downloaded: {successful}")
    if duplicates > 0:
        print(f"  ⊘ Duplicates skipped: {duplicates}")
    if failed > 0:
        print(f"  ✗ Failed: {failed}")
    print(f"{'=' * 60}")

    if successful > 0:
        print("\nConnection strengthened. Community enriched.")
        print("Ubuntu: 'I am because we are'")

if __name__ == "__main__":
    main()
