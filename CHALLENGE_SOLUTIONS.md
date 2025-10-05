# Challenge Questions - Solutions

## Enhanced Ubuntu Image Fetcher

This document explains how each challenge question was addressed in `image_fetcher_enhanced.py`.

---

## Challenge 1: Handle Multiple URLs at Once

### Implementation:
- User is prompted to choose between single or multiple image downloads
- For multiple URLs, user enters them one per line (press Enter twice to finish)
- All URLs are stored in a list and processed sequentially
- Progress indicator shows `[current/total]` for each download

### Code Location:
```python
# Lines 130-147: User input for single/multiple URLs
if choice == "2":
    print("\nEnter URLs (one per line, press Enter twice when done):")
    while True:
        url = input().strip()
        if not url:
            break
        urls.append(url)
```

---

## Challenge 2: Security Precautions for Unknown Sources

### Implemented Security Measures:

#### 1. **URL Scheme Validation**
- Only allows `http://` and `https://` URLs
- Prevents file:// or other potentially dangerous schemes
```python
def validate_url(url):
    parsed = urlparse(url)
    if parsed.scheme not in ['http', 'https']:
        raise ValueError("Only HTTP and HTTPS URLs are allowed")
```

#### 2. **Content-Type Validation**
- Checks HTTP `Content-Type` header before saving
- Only allows known image MIME types
```python
ALLOWED_IMAGE_TYPES = {
    'image/jpeg', 'image/jpg', 'image/png', 'image/gif',
    'image/webp', 'image/bmp', 'image/svg+xml'
}
```

#### 3. **File Size Limits**
- Maximum file size: 10 MB
- Checked via `Content-Length` header (before download)
- Verified after download (actual size)
```python
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
```

#### 4. **Streaming Download**
- Uses `stream=True` to check headers before downloading full content
- Prevents downloading large malicious files

#### 5. **Respectful User-Agent**
- Identifies the bot properly to web servers
```python
headers = {
    'User-Agent': 'Ubuntu-Image-Fetcher/1.0 (Educational Tool)'
}
```

#### 6. **Timeout Protection**
- 10-second timeout prevents hanging on unresponsive servers

---

## Challenge 3: Prevent Downloading Duplicate Images

### Implementation:

#### 1. **SHA-256 Hash-Based Duplicate Detection**
```python
def calculate_file_hash(content):
    """Calculate SHA-256 hash of file content"""
    return hashlib.sha256(content).hexdigest()
```

#### 2. **Pre-scan Existing Files**
- Scans `Fetched_Images` directory before downloading
- Builds hash dictionary of all existing files
```python
def get_existing_hashes(directory):
    """Get hashes of all existing files"""
    # Returns dict: {hash: filename}
```

#### 3. **Duplicate Detection Flow**
- Calculate hash of downloaded content
- Compare with existing hashes
- Skip save if duplicate found
- Inform user which file is the duplicate

#### 4. **Batch Duplicate Prevention**
- Tracks hashes within the current batch
- Prevents downloading the same image multiple times in one session

---

## Challenge 4: Important HTTP Headers to Check

### Headers Implemented:

#### 1. **Content-Type** ✓
- **Why:** Verifies the file is actually an image
- **Action:** Reject if not an image MIME type
```python
content_type = response.headers.get('Content-Type', '').lower()
if not any(img_type in content_type for img_type in ALLOWED_IMAGE_TYPES):
    return False, "Invalid content type"
```

#### 2. **Content-Length** ✓
- **Why:** Know file size before downloading
- **Action:** Reject files larger than 10 MB
```python
content_length = response.headers.get('Content-Length')
if content_length and int(content_length) > MAX_FILE_SIZE:
    return False, "File too large"
```

#### 3. **User-Agent (Request Header)** ✓
- **Why:** Identify ourselves respectfully to servers
- **Action:** Set custom User-Agent
```python
headers = {'User-Agent': 'Ubuntu-Image-Fetcher/1.0 (Educational Tool)'}
```

### Additional Headers to Consider (Not Implemented):

- **Content-Disposition:** Could provide better filename
- **Last-Modified:** Could track when image was last updated
- **ETag:** Could implement smarter caching
- **Content-Encoding:** Could handle compressed responses

---

## Error Handling Improvements

### Specific Exception Handling:
```python
except requests.exceptions.Timeout:
    # Handle timeout specifically
except requests.exceptions.ConnectionError:
    # Handle connection issues
except requests.exceptions.HTTPError:
    # Handle HTTP errors (4xx, 5xx)
except ValueError:
    # Handle validation errors
```

---

## Additional Features

### 1. **Filename Conflict Resolution**
- If filename exists, appends `_1`, `_2`, etc.
- Prevents overwriting existing files

### 2. **Smart Filename Generation**
- Uses URL basename when available
- Falls back to hash-based name with correct extension
- Extension derived from Content-Type

### 3. **Statistics Summary**
- Shows successful downloads
- Shows duplicates skipped
- Shows failed downloads

### 4. **Progress Indicators**
- Shows current/total progress
- URL preview (truncated to 60 chars)
- File size in bytes

---

## Ubuntu Principles Honored

✓ **Community:** Connects respectfully to web servers
✓ **Respect:** Graceful error handling, proper User-Agent
✓ **Sharing:** Organized storage for later use
✓ **Practicality:** Real security features, duplicate prevention
✓ **Transparency:** Clear feedback to user about what's happening

---

## Usage Examples

### Single Image:
```
Enter your choice (1 or 2): 1
Please enter the image URL: https://example.com/image.jpg
```

### Multiple Images:
```
Enter your choice (1 or 2): 2
Enter URLs (one per line, press Enter twice when done):
https://example.com/image1.jpg
https://example.com/image2.png
https://example.com/image3.gif
[press Enter]
```

---

## Testing Recommendations

1. **Valid image URL:** Should download successfully
2. **Duplicate URL:** Should detect and skip
3. **Non-image URL:** Should reject (wrong Content-Type)
4. **Invalid URL:** Should handle error gracefully
5. **Timeout scenario:** Use a slow server
6. **Large file:** Should reject if over 10 MB
7. **Same image, different URL:** Should detect duplicate by hash

---

## Dependencies

```bash
pip install requests
```

No additional dependencies needed (uses built-in: os, hashlib, urllib.parse)
