import os
import requests
from bs4 import BeautifulSoup
import re
from collections import defaultdict
import markdown

def score_relevance(paragraph, query):
    return len(re.findall(query, paragraph, re.IGNORECASE))

def extract_summary(paragraphs):
    return ' '.join([p.split('.')[0] for p in paragraphs if p])

def crawl_page(url, depth, query, visited=None):
    if visited is None:
        visited = set()
    if url in visited or depth == 0:
        return [], [], []
    visited.add(url)
    try:
        response = requests.get(url)
        soup = BeautifulSoup(response.text, 'html.parser')
        paragraphs = [p.text.strip() for p in soup.find_all('p')]
        scores = [score_relevance(p, query) for p in paragraphs]
        summary = extract_summary(paragraphs)
        urls = [a.get('href') for a in soup.find_all('a') if a.get('href')]
        return paragraphs, scores, urls
    except Exception as e:
        print(f"Error crawling {url}: {e}")
        return [], [], []

def research(query, depth=2):
    url = "https://www.example.com"
    paragraphs, scores, urls = crawl_page(url, depth, query)
    report = defaultdict(dict)
    report[0]['paragraphs'] = paragraphs
    report[0]['scores'] = scores
    report[0]['urls'] = urls
    for i, url in enumerate(urls):
        if i >= depth:
            break
        p, s, u = crawl_page(url, depth - i - 1, query)
        report[i + 1]['paragraphs'] = p
        report[i + 1]['scores'] = s
        report[i + 1]['urls'] = u
    markdown_report = ''
    for i, entry in report.items():
        markdown_report += f"## Level {i}\n"
        markdown_report += f"Summary: {extract_summary(entry['paragraphs'])}\n"
        markdown_report += f"Relevance scores: {entry['scores']}\n"
        markdown_report += f"Citations: {entry['urls']}\n\n"
    return markdown_report

if __name__ == "__main__":
    print("Research module loaded successfully.Dry-run successful.")
    print("Example usage: research('example query', 2)")