# blood_business: the contract is that of hero_business, the service has a name of its own
# The program is hbiz: the service and the command line, from server/. The service keeps the name blood_business.
# Its screens are the happ services/hero_business/happs2/business, which hnav shows.
NAME     = hbiz
CONTRACT = hero_business

##@ blood_business
.PHONY: contract
contract: ## Copy the contract again from ../hero_business, but for happs2, which is ours. Commit it by itself
	@rsync -a --delete --exclude=/happs --exclude=/happs2 ../hero_business/services/hero_business/ services/hero_business/
	@git status --short services

##@ The screens (happs2/business)
HAPP = services/hero_business/happs2/business
.PHONY: happ happ-check happ-test
happ: ## Open the screens as they are here. The server must run: make run
	@hnav --app $(HAPP)

happ-check: ## Read every screen and say what is wrong with it
	@hnav --check $(HAPP)

happ-test: happ-check ## What people do in the screens, in windows off the screen, on the service that runs here. What it makes it takes away
	@integration_test/happ_test.py

##@ Documentation
.PHONY: docs-check docs-build
docs-check: ## Verify manual chapter order and naming
	@hdocs check docs/blood_business_manual

docs-build: ## Build the Blood Business manual (PDF + ebook) with strict checks
	@hdocs build docs/blood_business_manual --strict
