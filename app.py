from flask import Flask, render_template, request, jsonify, send_file
import requests
from bs4 import BeautifulSoup
import os
import json
from datetime import datetime
from urllib.parse import urljoin, urlparse
import csv
import io

# Selenium imports
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time

app = Flask(__name__)

# Cache for repeated requests
request_cache = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

def fetch_with_requests(url):
    """Optimized requests fetching with caching"""
    if url in request_cache:
        return request_cache[url]
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate",
        "Connection": "keep-alive",
    }
    
    resp = requests.get(url, timeout=15, headers=headers)
    resp.raise_for_status()
    request_cache[url] = resp.text
    return resp.text

def fetch_with_selenium(url, wait_seconds=3):
    """Optimized Selenium fetching"""
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-logging")
    options.add_argument("--log-level=3")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    
    try:
        driver.set_page_load_timeout(30)
        driver.get(url)
        time.sleep(wait_seconds)
        page_source = driver.execute_script("return document.documentElement.outerHTML;")
        return page_source
    finally:
        driver.quit()

def extract_metadata(soup, url):
    """Extract page metadata"""
    metadata = {
        'title': '',
        'description': '',
        'keywords': '',
        'author': '',
        'og_image': ''
    }
    
    # Title
    title_tag = soup.find('title')
    if title_tag:
        metadata['title'] = title_tag.get_text(strip=True)
    
    # Meta tags
    meta_desc = soup.find('meta', attrs={'name': 'description'})
    if meta_desc:
        metadata['description'] = meta_desc.get('content', '')
    
    meta_keywords = soup.find('meta', attrs={'name': 'keywords'})
    if meta_keywords:
        metadata['keywords'] = meta_keywords.get('content', '')
    
    meta_author = soup.find('meta', attrs={'name': 'author'})
    if meta_author:
        metadata['author'] = meta_author.get('content', '')
    
    # Open Graph image
    og_image = soup.find('meta', property='og:image')
    if og_image:
        metadata['og_image'] = urljoin(url, og_image.get('content', ''))
    
    return metadata

def extract_images(soup, url, max_images=20):
    """Extract images from page"""
    images = []
    img_tags = soup.find_all('img', limit=max_images)
    
    for img in img_tags:
        src = img.get('src') or img.get('data-src') or img.get('data-lazy')
        if src:
            full_url = urljoin(url, src)
            alt = img.get('alt', '')
            width = img.get('width', '')
            height = img.get('height', '')
            images.append({
                'src': full_url, 
                'alt': alt,
                'width': width,
                'height': height
            })
    
    return images

def extract_videos(soup, url, max_videos=10):
    """Extract videos from page"""
    videos = []
    
    # HTML5 video tags
    video_tags = soup.find_all('video', limit=max_videos)
    for video in video_tags:
        sources = video.find_all('source')
        video_data = {
            'type': 'html5',
            'sources': [],
            'poster': urljoin(url, video.get('poster', '')) if video.get('poster') else None,
            'controls': video.has_attr('controls'),
            'autoplay': video.has_attr('autoplay')
        }
        
        for source in sources:
            src = source.get('src')
            if src:
                video_data['sources'].append({
                    'src': urljoin(url, src),
                    'type': source.get('type', '')
                })
        
        if video_data['sources']:
            videos.append(video_data)
    
    # iframes (YouTube, Vimeo, etc.)
    iframe_tags = soup.find_all('iframe', limit=max_videos - len(videos))
    for iframe in iframe_tags:
        src = iframe.get('src', '')
        if any(domain in src for domain in ['youtube.com', 'youtu.be', 'vimeo.com', 'dailymotion.com']):
            videos.append({
                'type': 'iframe',
                'src': urljoin(url, src),
                'width': iframe.get('width', ''),
                'height': iframe.get('height', ''),
                'title': iframe.get('title', '')
            })
    
    return videos

def extract_audio(soup, url, max_audio=10):
    """Extract audio from page"""
    audio_list = []
    
    audio_tags = soup.find_all('audio', limit=max_audio)
    for audio in audio_tags:
        sources = audio.find_all('source')
        audio_data = {
            'sources': [],
            'controls': audio.has_attr('controls'),
            'autoplay': audio.has_attr('autoplay')
        }
        
        for source in sources:
            src = source.get('src')
            if src:
                audio_data['sources'].append({
                    'src': urljoin(url, src),
                    'type': source.get('type', '')
                })
        
        if audio_data['sources']:
            audio_list.append(audio_data)
    
    return audio_list

def extract_tables(soup, max_tables=5):
    """Extract tables from page"""
    tables = []
    table_tags = soup.find_all('table', limit=max_tables)
    
    for table in table_tags:
        table_data = {
            'headers': [],
            'rows': []
        }
        
        # Extract headers
        thead = table.find('thead')
        if thead:
            headers = thead.find_all(['th', 'td'])
            table_data['headers'] = [h.get_text(strip=True) for h in headers]
        else:
            # Try first row
            first_row = table.find('tr')
            if first_row:
                headers = first_row.find_all(['th', 'td'])
                table_data['headers'] = [h.get_text(strip=True) for h in headers]
        
        # Extract rows
        tbody = table.find('tbody')
        rows = tbody.find_all('tr') if tbody else table.find_all('tr')
        
        for row in rows[:20]:  # Limit rows
            cells = row.find_all(['td', 'th'])
            row_data = [cell.get_text(strip=True) for cell in cells]
            if row_data and row_data != table_data['headers']:
                table_data['rows'].append(row_data)
        
        if table_data['rows']:
            tables.append(table_data)
    
    return tables

def extract_code_blocks(soup, max_blocks=10):
    """Extract code blocks from page"""
    code_blocks = []
    
    # Pre/code tags
    pre_tags = soup.find_all('pre', limit=max_blocks)
    for pre in pre_tags:
        code = pre.find('code')
        if code:
            language = ''
            # Try to detect language from class
            if code.get('class'):
                for cls in code.get('class'):
                    if cls.startswith('language-'):
                        language = cls.replace('language-', '')
                        break
            
            code_blocks.append({
                'language': language,
                'code': code.get_text()
            })
        else:
            code_blocks.append({
                'language': '',
                'code': pre.get_text()
            })
    
    return code_blocks

def extract_links(soup, url, max_links=30):
    """Extract links from page"""
    links = []
    base_domain = urlparse(url).netloc
    
    a_tags = soup.find_all('a', href=True, limit=max_links)
    
    for a in a_tags:
        href = a.get('href')
        text = a.get_text(strip=True)
        full_url = urljoin(url, href)
        
        # Determine if internal or external
        link_domain = urlparse(full_url).netloc
        is_internal = link_domain == base_domain
        
        if text and href and not href.startswith('#'):
            links.append({
                'url': full_url,
                'text': text[:100],
                'type': 'internal' if is_internal else 'external'
            })
    
    return links

def extract_videos(soup, url, max_videos=10):
    """Extract videos from page"""
    videos = []
    
    # Find video tags
    video_tags = soup.find_all('video', limit=max_videos)
    for video in video_tags:
        src = video.get('src')
        poster = video.get('poster')
        
        # Check for source tags inside video
        if not src:
            source = video.find('source')
            if source:
                src = source.get('src')
        
        if src:
            full_url = urljoin(url, src)
            poster_url = urljoin(url, poster) if poster else None
            videos.append({
                'src': full_url,
                'poster': poster_url,
                'type': 'video'
            })
    
    # Find iframe embeds (YouTube, Vimeo, etc.)
    iframes = soup.find_all('iframe', limit=max_videos)
    for iframe in iframes:
        src = iframe.get('src', '')
        if any(platform in src for platform in ['youtube', 'vimeo', 'dailymotion', 'twitch']):
            videos.append({
                'src': src,
                'poster': None,
                'type': 'embed'
            })
    
    return videos

def extract_audio(soup, url, max_audio=10):
    """Extract audio files from page"""
    audio_files = []
    
    # Find audio tags
    audio_tags = soup.find_all('audio', limit=max_audio)
    for audio in audio_tags:
        src = audio.get('src')
        
        # Check for source tags inside audio
        if not src:
            source = audio.find('source')
            if source:
                src = source.get('src')
        
        if src:
            full_url = urljoin(url, src)
            audio_files.append({
                'src': full_url,
                'type': src.split('.')[-1] if '.' in src else 'unknown'
            })
    
    # Find links to audio files
    audio_links = soup.find_all('a', href=True)
    for link in audio_links:
        href = link.get('href')
        if any(ext in href.lower() for ext in ['.mp3', '.wav', '.ogg', '.m4a', '.flac']):
            full_url = urljoin(url, href)
            text = link.get_text(strip=True)
            audio_files.append({
                'src': full_url,
                'type': href.split('.')[-1],
                'title': text[:100] if text else None
            })
    
    return audio_files[:max_audio]

@app.route('/api/scrape', methods=['POST'])
def api_scrape():
    data = request.json
    url = data.get('url')
    selector = data.get('selector')
    max_items = int(data.get('max_items') or 20)
    js_render = bool(data.get('js_render'))
    extract_meta = bool(data.get('extract_meta'))
    extract_imgs = bool(data.get('extract_images'))
    extract_lnks = bool(data.get('extract_links'))
    extract_vids = bool(data.get('extract_videos'))
    extract_aud = bool(data.get('extract_audio'))
    extract_tbls = bool(data.get('extract_tables'))
    extract_code = bool(data.get('extract_code'))

    if not url:
        return jsonify({'error': 'URL gerekli.'}), 400

    try:
        # Fetch HTML
        if js_render:
            html = fetch_with_selenium(url, wait_seconds=4)
        else:
            html = fetch_with_requests(url)
    except Exception as e:
        return jsonify({'error': f'URL elýeterli däl: {str(e)}'}), 400

    soup = BeautifulSoup(html, 'html.parser')
    
    # Extract text elements
    elements = []
    try:
        if selector:
            items = soup.select(selector)
        else:
            items = soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'span', 'a', 'div', 'article', 'section'])
        
        for el in items[:max_items]:
            text = el.get_text(separator=' ', strip=True)
            if len(text) > 10:  # Filter out very short texts
                href = el.get('href') if el.name == 'a' else None
                elements.append({
                    'tag': el.name,
                    'text': text[:500],  # Limit text length
                    'href': urljoin(url, href) if href else None
                })
    except Exception as e:
        return jsonify({'error': f'Selector problemi: {str(e)}'}), 400

    # Build response
    response = {
        'source': url,
        'scraped_at': datetime.now().isoformat(),
        'count': len(elements),
        'items': elements
    }
    
    # Optional extractions
    if extract_meta:
        response['metadata'] = extract_metadata(soup, url)
    
    if extract_imgs:
        response['images'] = extract_images(soup, url)
    
    if extract_lnks:
        response['links'] = extract_links(soup, url)
    
    if extract_vids:
        response['videos'] = extract_videos(soup, url)
    
    if extract_aud:
        response['audio'] = extract_audio(soup, url)
    
    if extract_tbls:
        response['tables'] = extract_tables(soup)
    
    if extract_code:
        response['code_blocks'] = extract_code_blocks(soup)
    
    return jsonify(response)

@app.route('/api/export', methods=['POST'])
def api_export():
    """Export scraped data to CSV or JSON"""
    data = request.json
    items = data.get('items', [])
    format_type = data.get('format', 'json')
    
    if format_type == 'csv':
        output = io.StringIO()
        if items:
            writer = csv.DictWriter(output, fieldnames=items[0].keys())
            writer.writeheader()
            writer.writerows(items)
        
        output.seek(0)
        return send_file(
            io.BytesIO(output.getvalue().encode()),
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'scrape_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        )
    else:
        # JSON export
        output = json.dumps(items, indent=2, ensure_ascii=False)
        return send_file(
            io.BytesIO(output.encode()),
            mimetype='application/json',
            as_attachment=True,
            download_name=f'scrape_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
        )

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get scraping history from session storage"""
    # This would normally use a database, but for simplicity we'll return empty
    return jsonify({'history': []})

@app.route('/api/clear-cache', methods=['POST'])
def clear_cache():
    """Clear request cache"""
    global request_cache
    request_cache = {}
    return jsonify({'message': 'Cache cleared'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5007, debug=True)