# blood_business: the contract is that of hero_business, the service has a name of its own
# The two programs: hbiz (the service and the command line, the recipe in the Makefile, from server/)
# and hbiz_ui (the window only, from ui/). The server keeps the name blood_business.
NAME     = hbiz
CONTRACT = hero_business

##@ blood_business
.PHONY: contract
contract: ## Copy the contract again from ../hero_business, but for happs2, which is ours. Commit it by itself
	@rsync -a --delete --exclude=/happs --exclude=/happs2 ../hero_business/services/hero_business/ services/hero_business/
	@git status --short services

##@ The business window (ui/)
UI_HOME ?= $(HOME)/.local/blood-ui
.PHONY: ui ui-run ui-test install-ui test-ui-harness ui-qa
ui: libs ## The window, in target/hbiz_ui
	@mkdir -p target
	@$(BLOOD_LIB)/scripts/build_window.py biz_ui.main target/hbiz_ui.new && mv -f target/hbiz_ui.new target/hbiz_ui

# The build farm makes `release` and then this one, and takes the programs that stand in target/.
.PHONY: app
app: ui

install-ui: ui ## Build the window and put it in ~/hero/bin, as hbiz_ui
	@mkdir -p $(BIN) && cp target/hbiz_ui $(BIN)/hbiz_ui.new && mv -f $(BIN)/hbiz_ui.new $(BIN)/hbiz_ui

# `make install` puts both there: the recipe in the Makefile does hbiz, this adds hbiz_ui.
install: install-ui

ui-run: ui ## Build it and open it. The server must run: make run
	@target/hbiz_ui

test-ui-harness: ui ## Run hostless UI harness & effect tests in staged window workspace
	@cd target/window-$$(sed -n 's/.*toolchain: "\([^"]*\)".*/\1/p' workspace.blood) && BLOOD_CC="$(BLOOD_CC)" $(BLOOD) test --guard ui

ui-qa: ui ## Capture light and dark Business QA PNGs and loading strip and validate each PNG
	@mkdir -p target/snaps
	@scenes="$$($(wildcard $(UI_HOME)/bin/ui-run) target/hbiz_ui --list-scenes)"; \
	for s in overview_empty overview_loading overview_populated overview_error sales_board companies_list; do \
	  echo "$$scenes" | grep -qx "$$s" || { echo "Missing scene: $$s" >&2; exit 1; }; \
	done
	@for s in overview_empty overview_loading overview_populated overview_error sales_board companies_list; do \
	  for th in light dark; do \
	    $(wildcard $(UI_HOME)/bin/ui-run) target/hbiz_ui --scene $$s --theme $$th --size 1280x860 --motion instant --snap target/snaps/$${s}_$${th}.png || exit 1; \
	  done; \
	done
	@$(wildcard $(UI_HOME)/bin/ui-run) target/hbiz_ui --scene overview_loading --theme light --size 1280x820 --frames 24 --strip target/snaps/overview_loading_light_strip.png
	@$(wildcard $(UI_HOME)/bin/ui-run) target/hbiz_ui --scene overview_loading --theme dark --size 1280x820 --frames 24 --strip target/snaps/overview_loading_dark_strip.png
	@python3 -c 'import pathlib, struct; files = [f"target/snaps/{s}_{t}.png" for s in ("overview_empty","overview_loading","overview_populated","overview_error","sales_board","companies_list") for t in ("light","dark")] + ["target/snaps/overview_loading_light_strip.png", "target/snaps/overview_loading_dark_strip.png"]; bad = [f for f in files if not pathlib.Path(f).read_bytes().startswith(b"\x89PNG\r\n\x1a\n") or len(pathlib.Path(f).read_bytes()) <= 2048 or struct.unpack(">II", pathlib.Path(f).read_bytes()[16:24])[0] < 1280]; assert not bad, f"invalid pngs: {bad}"; print(f"OK: verified {len(files)} PNG captures in target/snaps/")'

ui-test: ui release ## The main work in the window, off the screen, on test servers of its own. PICTURES=<folder> keeps what it saw
	@$(MAKE) --no-print-directory -C $(BLOOD_LIB) build-mcp
	@ui/test/window_test.py target/hbiz_ui $(PICTURES)
	@ui/test/demo.py up && BUSINESS_SERVICE=test_business_app target/hbiz_ui --load && ui/test/layout_test.py target/hbiz_ui $(PICTURES); code=$$?; ui/test/demo.py down; exit $$code

##@ Documentation
.PHONY: docs-check docs-build
docs-check: ## Verify manual chapter order and naming
	@hdocs check docs/blood_business_manual

docs-build: ## Build the Blood Business manual (PDF + ebook) with strict checks
	@hdocs build docs/blood_business_manual --strict
