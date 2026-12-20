# Shared local build and smoke-test targets for all sloppack examples.
APP_ID := $(shell sed -n 's:.*<id>\(.*\)</id>.*:\1:p' *.metainfo.xml | head -1)
MANIFEST := packaging/$(APP_ID).yml
BUILDER ?= flatpak run --user org.flatpak.Builder
PYTHON ?= python3
.PHONY: help build test flatpak clean

help:
	@echo "make build   build the static web demo"
	@echo "make test    build and exercise the slider and SVG export in Chromium"
	@echo "make flatpak build and install the local Flatpak"
	@echo "make clean   remove generated build outputs"

build:
	@if [ -f package-lock.json ]; then npm ci && npm run build; \
	elif [ -f go.mod ]; then go run . && cp style.css art.js save.js dist/; \
	elif [ -f Cargo.toml ]; then cargo run --locked && cp style.css art.js save.js dist/; \
	else python3 build.py && cp style.css art.js save.js dist/; fi

test: build
	$(PYTHON) -m unittest discover -s tests -p 'test_*.py' -v

flatpak: build
	flatpak remote-add --user --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo
	$(BUILDER) --user --install-deps-from=flathub --disable-rofiles-fuse --force-clean \
		--default-branch=stable --repo=repo --install build-dir $(MANIFEST)

clean:
	rm -rf dist build-dir .flatpak-builder repo
