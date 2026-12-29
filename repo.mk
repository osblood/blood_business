# blood_business: the contract is that of hero_business, the service has a name of its own
# The programs are hbiz (the window) and hbiz_server (the service, which keeps the name blood_business).
NAME     = hbiz_server
CONTRACT = hero_business

##@ blood_business
.PHONY: contract
contract: ## Copy the contract again from ../hero_business. Commit it by itself
	@rsync -a --delete ../hero_business/services/hero_business/ services/hero_business/
	@git status --short services

##@ The business in a window (desktop/)
.PHONY: app app-run app-test install-app
app: libs ## The window, in target/business_app
	@mkdir -p target
	@$(BLOOD) build business_app.main -o target/business_app.new && mv -f target/business_app.new target/business_app

install-app: app ## Build the window and put it in ~/hero/bin, as hbiz
	@mkdir -p $(BIN) && cp target/business_app $(BIN)/hbiz.new && mv -f $(BIN)/hbiz.new $(BIN)/hbiz

# `make install` puts both there: the recipe in the Makefile does hbiz_server.
install: install-app

app-run: app ## Build it and open it. The server must run: make run
	@target/business_app

app-test: app release ## The main work in the window, off the screen, on test servers of its own. PICTURES=<folder> keeps what it saw
	@$(MAKE) --no-print-directory -C $(BLOOD_LIB) build-mcp
	@desktop/test/window_test.py target/business_app $(PICTURES)
	@desktop/test/demo.py up && target/business_app --load && desktop/test/layout_test.py target/business_app $(PICTURES); code=$$?; desktop/test/demo.py down; exit $$code
