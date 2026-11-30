#!/usr/bin/env python3
"""
Zero-Dependency NCBI PubMed Search Tool

Fetches peer-reviewed medical and scientific literature directly from NCBI Entrez E-utilities
using only the Python standard library (urllib, json, xml).
Optionally reads NCBI_API_KEY from environment or a local .env file.
"""

import os
import sys
import json
import argparse
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path


def load_dotenv():
    """Load .env from current or parent directories if present."""
    current = Path(__file__).resolve()
    for parent in [Path.cwd(), current.parent, current.parent.parent]:
        env_file = parent / ".env"
        if env_file.exists():
            with open(env_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        k = k.strip()
                        v = v.strip().strip('"').strip("'")
                        if k not in os.environ:
                            os.environ[k] = v
            break


def pubmed_search(query: str, count: int = 5, fetch_abstracts: bool = True):
    """Search PubMed for scientific papers and return structured metadata and abstracts."""
    load_dotenv()
    api_key = os.getenv("NCBI_API_KEY")

    headers = {"User-Agent": "PubMedSearchCLI/1.0"}
    count = max(1, min(count, 20))

    esearch_params = {
        "db": "pubmed",
        "term": query,
        "retmode": "json",
        "retmax": str(count),
        "sort": "relevance",
    }
    if api_key:
        esearch_params["api_key"] = api_key

    esearch_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?{urllib.parse.urlencode(esearch_params)}"
    req = urllib.request.Request(esearch_url, headers=headers)

    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            id_list = data.get("esearchresult", {}).get("idlist", [])
    except Exception as e:
        sys.stderr.write(f"Error querying PubMed esearch: {e}\n")
        return []

    if not id_list:
        return []

    esummary_params = {
        "db": "pubmed",
        "id": ",".join(id_list),
        "retmode": "json",
    }
    if api_key:
        esummary_params["api_key"] = api_key

    esummary_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?{urllib.parse.urlencode(esummary_params)}"
    req_summary = urllib.request.Request(esummary_url, headers=headers)

    summaries = {}
    try:
        with urllib.request.urlopen(req_summary, timeout=12) as resp:
            s_data = json.loads(resp.read().decode("utf-8"))
            summaries = s_data.get("result", {})
    except Exception as e:
        sys.stderr.write(f"Error querying PubMed esummary: {e}\n")

    abstracts = {}
    if fetch_abstracts:
        efetch_params = {
            "db": "pubmed",
            "id": ",".join(id_list),
            "retmode": "xml",
        }
        if api_key:
            efetch_params["api_key"] = api_key

        efetch_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?{urllib.parse.urlencode(efetch_params)}"
        req_fetch = urllib.request.Request(efetch_url, headers=headers)
        try:
            with urllib.request.urlopen(req_fetch, timeout=15) as resp:
                xml_data = resp.read()
                root = ET.fromstring(xml_data)
                for article in root.findall(".//PubmedArticle"):
                    pmid_elem = article.find(".//MedlineCitation/PMID")
                    if pmid_elem is not None and pmid_elem.text:
                        pmid = pmid_elem.text
                        abstract_texts = article.findall(".//Abstract/AbstractText")
                        if abstract_texts:
                            text_parts = []
                            for a in abstract_texts:
                                label = a.get("Label")
                                content = "".join(a.itertext()).strip()
                                if label:
                                    text_parts.append(f"{label}: {content}")
                                else:
                                    text_parts.append(content)
                            abstracts[pmid] = "\n".join(text_parts)
        except Exception as e:
            sys.stderr.write(f"Error fetching abstracts via efetch: {e}\n")

    results = []
    for pmid in id_list:
        meta = summaries.get(pmid, {})
        authors = [a.get("name") for a in meta.get("authors", []) if "name" in a]
        pubdate = meta.get("pubdate", "")
        journal = meta.get("source", "")
        title = meta.get("title", "").rstrip(".")

        results.append({
            "pmid": pmid,
            "title": title,
            "journal": journal,
            "pubdate": pubdate,
            "authors": authors[:4],
            "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            "doi": next((x["value"] for x in meta.get("articleids", []) if x.get("idtype") == "doi"), None),
            "abstract": abstracts.get(pmid, ""),
        })

    return results


def main():
    parser = argparse.ArgumentParser(description="Search NCBI PubMed for peer-reviewed scientific studies.")
    parser.add_argument("query", help="Scientific/medical search query (e.g., 'microplastics water filtration')")
    parser.add_argument("-c", "--count", type=int, default=5, help="Number of results (max 20, default 5)")
    parser.add_argument("--json", action="store_true", help="Output raw JSON instead of formatted text")
    parser.add_argument("--no-abstract", action="store_true", help="Do not fetch full abstract text")

    args = parser.parse_args()
    results = pubmed_search(args.query, count=args.count, fetch_abstracts=not args.no_abstract)

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return

    print(f"\nPubMed Results for: '{args.query}' ({len(results)} found)\n" + "=" * 70)
    for idx, r in enumerate(results, 1):
        authors_str = ", ".join(r["authors"]) if r["authors"] else "Unknown"
        print(f"\n[{idx}] {r['title']}")
        print(f"    Journal:  {r['journal']} ({r['pubdate']}) | PMID: {r['pmid']}")
        print(f"    Authors:  {authors_str}")
        print(f"    URL:      {r['url']}")
        if r.get("doi"):
            print(f"    DOI:      https://doi.org/{r['doi']}")
        if r["abstract"]:
            preview = r["abstract"][:300] + "..." if len(r["abstract"]) > 300 else r["abstract"]
            print(f"    Abstract:\n       {preview}")
    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
