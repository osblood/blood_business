# blood_business: the contract is that of hero_business, the service has a name of its own
NAME     = blood_business
CONTRACT = hero_business

##@ blood_business
.PHONY: contract
contract: ## Copy the contract again from ../hero_business. Commit it by itself
	@rsync -a --delete ../hero_business/services/hero_business/ services/hero_business/
	@git status --short services
