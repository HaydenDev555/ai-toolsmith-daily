#!/usr/bin/env python3
"""
AI Toolsmith Daily - Automated AI News Curator
Fetches, filters, and summarizes AI news from multiple sources
"""

import json
import re
from datetime import datetime
from urllib.parse import urlencode
from urllib.request import urlopen, Request

class AINewsAggregator:
    def __init__(self):
        self.sources = {
            'github_trending': self.fetch_github_trending,
            'hackernews': self.fetch_hackernews,
            'arxiv': self.fetch_arxiv_ai
        }
        self.news_items = []
    
    def fetch_github_trending(self):
        """Fetch trending AI repositories from GitHub"""
        try:
            url = "https://api.github.com/search/repositories"
            params = {
                'q': 'AI OR machine-learning OR llm created:>2026-02-01',
                'sort': 'stars',
                'order': 'desc',
                'per_page': '10'
            }
            query_string = urlencode(params)
            full_url = f"{url}?{query_string}"
            
            req = Request(full_url, headers={
                'User-Agent': 'AI-Toolsmith-Daily/1.0',
                'Accept': 'application/vnd.github.v3+json'
            })
            
            with urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode('utf-8'))
                items = []
                for item in data.get('items', [])[:5]:
                    items.append({
                        'title': item['name'],
                        'description': item['description'] or 'No description',
                        'url': item['html_url'],
                        'stars': item['stargazers_count'],
                        'source': 'GitHub',
                        'category': 'Code'
                    })
                return items
        except Exception as e:
            print(f"GitHub fetch error: {e}")
        return []
    
    def fetch_hackernews(self):
        """Fetch AI stories from Hacker News"""
        try:
            top_url = "https://hacker-news.firebaseio.com/v0/beststories.json"
            req = Request(top_url, headers={'User-Agent': 'AI-Toolsmith/1.0'})
            
            with urlopen(req, timeout=10) as response:
                story_ids = json.loads(response.read().decode('utf-8'))[:20]
                ai_stories = []
                
                for story_id in story_ids[:10]:
                    story_url = f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json"
                    story_req = Request(story_url, headers={'User-Agent': 'AI-Toolsmith/1.0'})
                    
                    try:
                        with urlopen(story_req, timeout=5) as story_resp:
                            story = json.loads(story_resp.read().decode('utf-8'))
                            title = story.get('title', '')
                            if any(kw in title.lower() for kw in ['ai', 'llm', 'gpt', 'openai', 'llama', 'claude', 'mcp', 'agent']):
                                ai_stories.append({
                                    'title': title,
                                    'description': f"Score: {story.get('score', 0)} - {story.get('descendants', 0)} comments",
                                    'url': story.get('url') or f"https://news.ycombinator.com/item?id={story_id}",
                                    'source': 'HackerNews',
                                    'category': 'News'
                                })
                    except:
                        continue
                
                return ai_stories[:5]
        except Exception as e:
            print(f"HN fetch error: {e}")
        return []
    
    def fetch_arxiv_ai(self):
        """Fetch latest AI papers from arXiv"""
        try:
            url = "http://export.arxiv.org/api/query"
            params = {
                'search_query': 'cat:cs.AI OR cat:cs.LG',
                'sortBy': 'submittedDate',
                'sortOrder': 'descending',
                'max_results': '5'
            }
            query_string = urlencode(params)
            full_url = f"{url}?{query_string}"
            
            req = Request(full_url, headers={'User-Agent': 'AI-Toolsmith/1.0'})
            
            with urlopen(req, timeout=10) as response:
                content = response.read().decode('utf-8')
                items = []
                entries = re.findall(r'<entry>(.*?)</entry>', content, re.DOTALL)
                
                for entry in entries[:3]:
                    title_match = re.search(r'<title>(.*?)</title>', entry, re.DOTALL)
                    summary_match = re.search(r'<summary>(.*?)</summary>', entry, re.DOTALL)
                    link_match = re.search(r'<id>(.*?)</id>', entry)
                    
                    if title_match and link_match:
                        title = title_match.group(1).replace('\n', ' ').strip()
                        summary = summary_match.group(1)[:150] + '...' if summary_match else 'New AI research'
                        items.append({
                            'title': title,
                            'description': summary,
                            'url': link_match.group(1),
                            'source': 'arXiv',
                            'category': 'Research'
                        })
                return items
        except Exception as e:
            print(f"arXiv fetch error: {e}")
        return []
    
    def fetch_all(self):
        """Fetch from all sources"""
        print("Fetching AI news from all sources...")
        for source_name, fetch_func in self.sources.items():
            try:
                items = fetch_func()
                self.news_items.extend(items)
                print(f"  ✓ {source_name}: {len(items)} items")
            except Exception as e:
                print(f"  ✗ {source_name}: {e}")
        
        print(f"\nTotal: {len(self.news_items)} news items")
        return self.news_items
    
    def generate_newsletter(self):
        """Generate daily newsletter markdown"""
        today = datetime.now().strftime("%Y-%m-%d")
        
        md = f"""# AI Toolsmith Daily - {today}

> Curated AI news, tools, and research for builders

---

## 📰 Today's Highlights

"""
        
        category_icons = {
            'News': '🔥',
            'Code': '💻',
            'Research': '📄'
        }
        
        for item in self.news_items:
            icon = category_icons.get(item['category'], '•')
            md += f"""### {icon} [{item['title']}]({item['url']})
**{item['source']}** • {item['category']}

{item['description']}

---

"""
        
        md += f"""
## 🤖 AI Insight

> "The future belongs to those who combine human creativity with AI's infinite scalability."

*AI Toolsmith Daily*

---

*Updated: {datetime.now().strftime("%Y-%m-%d %H:%M")} UTC*
*Built with OpenClaw • [Source](https://github.com/HaydenDev555/teng-studio)*
"""
        
        return md

if __name__ == "__main__":
    aggregator = AINewsAggregator()
    aggregator.fetch_all()
    newsletter = aggregator.generate_newsletter()
    
    today = datetime.now().strftime("%Y-%m-%d")
    output_file = f"newsletter-{today}.md"
    with open(output_file, 'w') as f:
        f.write(newsletter)
    
    print(f"\n✅ Newsletter generated: {output_file}")
    print(f"📊 Total items: {len(aggregator.news_items)}")
