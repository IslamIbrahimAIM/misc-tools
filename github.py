#!/usr/bin/env python3

import argparse
import asyncio
from dataclasses import dataclass
from typing import AsyncIterator

import httpx
from rich.console import Console
from rich.table import Table

console = Console()


@dataclass
class Repo:
    """
    Domain model representing a GitHub repository.
    """

    name: str
    stars: int
    language: str | None
    private: bool
    html_url: str


class GithubClient:
    """
    Async HTTP client for communicating with the GitHub API.
    """

    BASE_URL = "https://api.github.com"

    async def __aenter__(self):
        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            timeout=10,
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "github-analyzer",
            },
        )
        return self

    async def __aexit__(self, exc_type, exc, tb):
        await self.client.aclose()

    async def get(self, endpoint: str) -> httpx.Response:
        """
        Send a GET request to the GitHub API.
        """
        response = await self.client.get(endpoint)
        response.raise_for_status()
        return response


class ReposService:
    """
    Service responsible for GitHub repository business logic.
    """

    def __init__(self, github: GithubClient):
        self.github = github

    async def iter_user_repos(self, username: str) -> AsyncIterator[Repo]:
        """
        Stream repositories for a GitHub user.
        """

        response = await self.github.get(f"/users/{username}/repos")

        repos = response.json()

        for repo in repos:
            yield Repo(
                name=repo["name"],
                stars=repo["stargazers_count"],
                language=repo["language"],
                private=repo["private"],
                html_url=repo["html_url"],
            )


def build_table() -> Table:
    """
    Create a Rich table for displaying repositories.
    """

    table = Table(title="GitHub Repositories")

    table.add_column("Repository", style="cyan", no_wrap=True)
    table.add_column("Stars", justify="right", style="yellow")
    table.add_column("Language", style="green")
    table.add_column("Private", justify="center")
    table.add_column("URL", style="blue")

    return table


async def main() -> None:
    """
    Application entry point.
    """

    parser = argparse.ArgumentParser(description="Analyze GitHub repositories")

    parser.add_argument(
        "username",
        help="GitHub username",
    )

    args = parser.parse_args()

    table = build_table()

    try:
        async with GithubClient() as github:
            repos_service = ReposService(github)

            async for repo in repos_service.iter_user_repos(args.username):
                table.add_row(
                    repo.name,
                    str(repo.stars),
                    repo.language or "N/A",
                    "Yes" if repo.private else "No",
                    repo.html_url,
                )

        console.print(table)

    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 404:
            console.print("[bold red]User not found[/bold red]")
        else:
            console.print(
                f"[bold red]GitHub API error:[/bold red] " f"{exc.response.status_code}"
            )

    except httpx.RequestError as exc:
        console.print(f"[bold red]Network error:[/bold red] {exc}")


if __name__ == "__main__":
    asyncio.run(main())
