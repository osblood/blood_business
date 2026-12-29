# blood_business: the contract is that of hero_business, the service has a name of its own
# The two programs: hbiz (the service and the command line, the recipe in the Makefile, from server/)
# and hbiz_ui (the window only, from ui/). The server keeps the name blood_business.
NAME     = hbiz
CONTRACT = hero_business

##@ blood_business
.PHONY: contract
contract: ## Copy the contract again from ../hero_business, but for happs2, which is ours. Commit it by itself
	@rsync -a --delete --exclude=/happs2 ../hero_business/services/hero_business/ services/hero_business/
	@git status --short services

##@ The business window (ui/)
.PHONY: ui ui-run ui-test install-ui
ui: libs ## The window, in target/biz_ui
	@mkdir -p target
	@$(BLOOD_LIB)/scripts/build_window.py biz_ui.main target/biz_ui.new && mv -f target/biz_ui.new target/biz_ui

install-ui: ui ## Build the window and put it in ~/hero/bin, as hbiz_ui
	@mkdir -p $(BIN) && cp target/biz_ui $(BIN)/hbiz_ui.new && mv -f $(BIN)/hbiz_ui.new $(BIN)/hbiz_ui

# `make install` puts both there: the recipe in the Makefile does hbiz, this adds hbiz_ui.
install: install-ui

ui-run: ui ## Build it and open it. The server must run: make run
	@target/biz_ui

ui-test: ui release ## The main work in the window, off the screen, on test servers of its own. PICTURES=<folder> keeps what it saw
	@$(MAKE) --no-print-directory -C $(BLOOD_LIB) build-mcp
	@ui/test/window_test.py target/biz_ui $(PICTURES)
	@ui/test/demo.py up && BUSINESS_SERVICE=test_business_app target/biz_ui --load && ui/test/layout_test.py target/biz_ui $(PICTURES); code=$$?; ui/test/demo.py down; exit $$code
