import httpx

from ._common import searxng_search

ENGINE_NAME = "ansible"
ENGINE_LABEL = "Ansible Galaxy"
ENGINE_DOMAIN = "galaxy.ansible.com"
CATEGORY = "Dev"
ALIASES = ["galaxy"]


async def search(client: httpx.AsyncClient, query: str) -> list[dict]:
  return await searxng_search(
      client,
      query,
      "google,bing,duckduckgo",
      ENGINE_NAME,
      fallback_engines=None,
      site="galaxy.ansible.com",
      fallback_snippet="Collection or role on Ansible Galaxy.",
  )
