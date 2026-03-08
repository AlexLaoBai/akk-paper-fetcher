#!/usr/bin/env python3
"""
AKK Paper Fetcher - 升级版论文抓取工具
功能：
1. PDF下载（多源、完整性验证）
2. 完整内容抓取（全文、摘要、图片）
3. 关键词分类
4. 批量处理
5. 知识库管理
6. 数据存储
"""

import asyncio
import re
import os
import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import requests
from urllib.parse import urlparse, quote

# 导入子模块
from pdf_downloader import PDFDownloader
from content_parser import ContentParser
from classifier import PaperClassifier
from storage import PaperStorage
from wiki_manager import WikiManager


class AKKPaperFetcher:
    """AKK论文抓取器"""
    
    def __init__(self, output_dir: str = "./akk_papers"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # 初始化子模块
        self.pdf_downloader = PDFDownloader(self.output_dir)
        self.content_parser = ContentParser()
        self.classifier = PaperClassifier()
        self.storage = PaperStorage(self.output_dir / "papers.db")
        self.wiki_manager = WikiManager()
        
        # 统计
        self.stats = {
            "total": 0,
            "success": 0,
            "failed": 0,
            "skipped": 0
        }
    
    def extract_pmid(self, input_str: str) -> Optional[str]:
        """提取PMID"""
        # URL格式
        if "pubmed" in input_str:
            match = re.search(r'/(\d+)/', input_str)
            if match:
                return match.group(1)
        # 直接是数字
        if input_str.isdigit():
            return input_str
        return None
    
    async def fetch_paper(self, pmid: str) -> Dict[str, Any]:
        """抓取单篇论文"""
        self.stats["total"] += 1
        print(f"\n📄 开始抓取论文 {pmid}...")
        
        try:
            # 1. 获取论文信息
            print("  📥 获取论文信息...")
            info = await self.get_paper_info(pmid)
            if not info:
                raise Exception("无法获取论文信息")
            
            print(f"   标题: {info.get('title', '')[:50]}...")
            
            # 2. 下载PDF
            pdf_path = None
            print("  📥 下载PDF...")
            pdf_result = await self.pdf_downloader.download(pmid, info.get("doi"), info.get("url"))
            if pdf_result["success"]:
                pdf_path = pdf_result["path"]
                print(f"   ✅ PDF下载成功: {pdf_path}")
            else:
                print(f"   ⚠️ PDF下载失败: {pdf_result.get('error')}")
            
            # 3. 解析内容
            print("  📝 解析内容...")
            content = await self.content_parser.parse(pmid, info)
            
            # 4. 分类
            print("  🏷️ 关键词分类...")
            tags = self.classifier.classify(info, content)
            info["tags"] = tags
            print(f"   标签: {', '.join(tags)}")
            
            # 5. 保存到数据库
            print("  💾 保存数据...")
            paper_id = self.storage.save_paper(info, pdf_path, content)
            
            # 6. 创建飞书文档（可选）
            # doc_url = await self.wiki_manager.create_doc(info, content)
            
            self.stats["success"] += 1
            
            return {
                "success": True,
                "pmid": pmid,
                "title": info.get("title"),
                "pdf_path": pdf_path,
                "tags": tags,
                "paper_id": paper_id
            }
            
        except Exception as e:
            self.stats["failed"] += 1
            print(f"   ❌ 抓取失败: {e}")
            return {
                "success": False,
                "pmid": pmid,
                "error": str(e)
            }
    
    async def get_paper_info(self, pmid: str) -> Optional[Dict[str, Any]]:
        """获取论文信息"""
        url = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
        
        try:
            resp = requests.get(url, timeout=30)
            html = resp.text
            
            info = {
                "pmid": pmid,
                "url": url,
                "title": "",
                "authors": "",
                "journal": "",
                "date": "",
                "doi": "",
                "pmc": "",
                "abstract": ""
            }
            
            # 提取信息
            patterns = {
                "title": r'<meta name="citation_title" content="([^"]+)"',
                "authors": r'<meta name="citation_authors" content="([^"]+)"',
                "journal": r'<meta name="citation_journal_title" content="([^"]+)"',
                "date": r'<meta name="citation_date" content="([^"]+)"',
                "doi": r'<meta name="citation_doi" content="([^"]+)"',
            }
            
            for key, pattern in patterns.items():
                match = re.search(pattern, html)
                if match:
                    info[key] = match.group(1)
            
            # PMC ID
            pmc_match = re.search(r'PMC(\d+)', html)
            if pmc_match:
                info["pmc"] = pmc_match.group(1)
            
            # 摘要
            abstract_match = re.search(r'<abstract[^>]*>(.*?)</abstract>', html, re.DOTALL)
            if abstract_match:
                abstract = abstract_match.group(1)
                abstract = re.sub(r'<[^>]+>', '', abstract)
                abstract = abstract.replace("&lt;", "<").replace("&gt;", ">")
                abstract = abstract.replace("&amp;", "&")
                info["abstract"] = abstract.strip()
            
            return info
            
        except Exception as e:
            print(f"获取论文信息失败: {e}")
            return None
    
    async def fetch_batch(self, inputs: List[str]) -> List[Dict[str, Any]]:
        """批量抓取"""
        results = []
        
        for input_str in inputs:
            # 提取PMID
            pmids = self.extract_pmids_from_input(input_str)
            
            for pmid in pmids:
                # 检查是否已存在
                if self.storage.exists(pmid):
                    print(f"⏭️ 跳过 {pmid} (已存在)")
                    self.stats["skipped"] += 1
                    continue
                
                result = await self.fetch_paper(pmid)
                results.append(result)
                
                # 小延迟避免限流
                await asyncio.sleep(1)
        
        return results
    
    def extract_pmids_from_input(self, input_str: str) -> List[str]:
        """从输入中提取PMID列表"""
        pmids = []
        
        # 逗号分隔
        if "," in input_str:
            for part in input_str.split(","):
                pmid = self.extract_pmid(part.strip())
                if pmid:
                    pmids.append(pmid)
        else:
            pmid = self.extract_pmid(input_str.strip())
            if pmid:
                pmids.append(pmid)
        
        return pmids
    
    def get_stats(self) -> Dict[str, int]:
        """获取统计信息"""
        return self.stats
    
    def export_excel(self, output_path: str = None):
        """导出Excel"""
        if not output_path:
            output_path = self.output_dir / f"akk_papers_{datetime.now().strftime('%Y%m%d')}.xlsx"
        
        self.storage.export_excel(str(output_path))
        return str(output_path)


async def main():
    """主函数"""
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python akk-paper-fetcher.py <PMID或关键词>")
        print("示例:")
        print("  python akk-paper-fetcher.py 35874661")
        print("  python akk-paper-fetcher.py 35874661,39406893")
        print("  python akk-paper-fetcher.py AKK 肥胖")
        sys.exit(1)
    
    # 初始化
    fetcher = AKKPaperFetcher()
    
    # 获取输入
    input_str = sys.argv[1]
    
    print(f"🎯 开始抓取: {input_str}")
    
    # 抓取
    results = await fetcher.fetch_batch([input_str])
    
    # 统计
    stats = fetcher.get_stats()
    print(f"\n📊 统计:")
    print(f"   总数: {stats['total']}")
    print(f"   成功: {stats['success']}")
    print(f"   失败: {stats['failed']}")
    print(f"   跳过: {stats['skipped']}")
    
    # 导出Excel
    if stats["success"] > 0:
        excel_path = fetcher.export_excel()
        print(f"\n📦 已导出Excel: {excel_path}")


if __name__ == "__main__":
    asyncio.run(main())
