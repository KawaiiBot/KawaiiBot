APP_NAME = KawaiiBot

target:
	@awk -F ':|##' '/^[^\t].+?:.*?##/ { printf "\033[0;36m%-15s\033[0m %s\n", $$1, $$NF }' $(MAKEFILE_LIST)

clean:  ## Clean the project
	rm -rf build dist *.egg-info .venv .ruff_cache
	rm uv.lock

git_pull:  ## Pull the latest code from git
	git pull

pm2_start:  ## Create a PM2 instance
	pm2 start uv --name $(APP_NAME) --interpreter none -- run index.py -u

pm2_restart:  ## Restart PM2
	pm2 restart $(APP_NAME)

type:  ## Run pyright
	@uv run pyright --pythonversion 3.13

lint:  ## Run ruff
	@uv run ruff check --config pyproject.toml

install:  ## Install the project
	uv sync

install_dev:	 ## Install the package in development mode
	uv sync --all-extras

soft_update: git_pull pm2_restart  ## Pull and reboot PM2
update: git_pull db_push pm2_restart  ## Pull, push database and reboot PM2
