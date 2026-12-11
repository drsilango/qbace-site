#!/usr/bin/env python3
"""Rebuild the whole site: blog first, then the practice pages and sitemap."""
import os, sys, runpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
print("== blog ==");     runpy.run_path(os.path.join(HERE, "build_blog.py"), run_name="__main__")
print("== practice ==")
runpy.run_path(os.path.join(HERE, "build_practice.py"), run_name="__main__")
