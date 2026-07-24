import asyncio
import logging
from typing import AsyncGenerator, Dict, Any, Optional
import aiohttp

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

# --- Custom Exceptions ---
class GitHubAPIError(Exception):
    """Base exception for GitHub API errors."""
    pass

class NotFoundError(GitHubAPIError):
    """Raised when a resource is not found (404)."""
    pass

class RateLimitError(GitHubAPIError):
    """Raised when GitHub rate limit is exceeded (429/403)."""
    pass

# --- Async API Client ---
class GitHubAPI:
    BASE_URL = "https://api.github.com"

    def __init__(self, token: Optional[str] = None):
        self.token = token
        self._session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Lazily creates or returns the shared ClientSession."""
        if self._session is None or self._session.closed:
            headers = {
                "Accept": "application/vnd.github.v3+json",
                "User-Agent": "AsyncGitHubClient/1.0"
            }
            if self.token:
                headers["Authorization"] = f"token {self.token}"
            
            self._session = aiohttp.ClientSession(
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=15)
            )
        return self._session

    async def close(self):
        """Closes the underlying aiohttp session."""
        if self._session and not self._session.closed:
            await self._session.close()

    async def _request(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """Internal helper for sending async HTTP GET requests with error mapping."""
        session = await self._get_session()
        url = f"{self.BASE_URL}/{endpoint.lstrip('/')}"

        async with session.get(url, params=params) as response:
            # Check rate limit headers
            remaining = response.headers.get("X-RateLimit-Remaining")
            if remaining and int(remaining) == 0:
                logging.warning("⚠️ GitHub API Rate Limit Exceeded!")
                raise RateLimitError("Rate limit exceeded. Try again later.")

            if response.status == 200:
                return await response.json()
            elif response.status == 404:
                raise NotFoundError(f"Resource not found at: {url}")
            elif response.status in (403, 429):
                raise RateLimitError(f"Rate limited or forbidden (Status {response.status}).")
            else:
                raise GitHubAPIError(f"GitHub API Error: {response.status} - {await response.text()}")

    async def get_user(self, username: str) -> Dict[str, Any]:
        """Fetches public user profile information."""
        return await self._request(f"users/{username}")

    async def get_repo(self, owner: str, repo: str) -> Dict[str, Any]:
        """Fetches repository details."""
        return await self._request(f"repos/{owner}/{repo}")

    async def get_user_repos(
        self, username: str, per_page: int = 5, max_pages: int = 2
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Async generator streaming user repositories across paginated endpoints."""
        page = 1
        while page <= max_pages:
            params = {"per_page": per_page, "page": page}
            repos = await self._request(f"users/{username}/repos", params=params)
            
            if not repos:
                break

            for repo in repos:
                yield repo

            page += 1

# --- Example Main Execution ---
async def main():
    client = GitHubAPI()

    try:
        logging.info("--- 1. Fetching Profile Details ---")
        user = await client.get_user("torvalds")
        logging.info(f"👤 Name: {user.get('name')} | Public Repos: {user.get('public_repos')}")

        logging.info("\n--- 2. Fetching Repository Details ---")
        repo = await client.get_repo("python", "cpython")
        logging.info(f"📦 Repo: {repo.get('full_name')} | ⭐ Stars: {repo.get('stargazers_count')}")

        logging.info("\n--- 3. Streaming Paginated User Repositories ---")
        async for repo_item in client.get_user_repos("torvalds", per_page=3, max_pages=2):
            logging.info(f"  • {repo_item['name']} (Language: {repo_item.get('language')})")

    except GitHubAPIError as e:
        logging.error(f"API Error encountered: {e}")
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(main())