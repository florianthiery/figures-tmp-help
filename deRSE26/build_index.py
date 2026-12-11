"""Builds the start page docs/index.html of the GitHub Pages site. The start page now lists every gallery and overview of the
repository, so it is built by docs_build/build_site.py; this file only keeps the old entry point alive (the gallery builders in
geographs/ and geolod/ call build_index.main()). On its own:
  cd /d C:\\git\\figures-tmp-help\\docs_build && pip install pillow pyyaml && python build_site.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'docs_build'))
import build_site


def main():
    build_site.main()


if __name__ == '__main__':
    main()
