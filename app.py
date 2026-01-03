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

def extract_images(soup, url, max_images=10):
    """Extract images from page"""
    images = []
    img_tags = soup.find_all('img', limit=max_images)
    
    for img in img_tags:
        src = img.get('src') or img.get('data-src')
        if src:
            full_url = urljoin(url, src)
            alt = img.get('alt', '')
            images.append({'src': full_url, 'alt': alt})
    
    return images

def extract_links(soup, url, max_links=20):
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
        
        if text and href:
            links.append({
                'url': full_url,
                'text': text[:100],
                'type': 'internal' if is_internal else 'external'
            })
    
    return links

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
            items = soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'li', 'span', 'a', 'div'])
        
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
    app.run(host='0.0.0.0', port=8050, debug=True)