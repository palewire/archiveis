"""A simple Python wrapper for the archive.is capturing service."""

import logging
import urllib.parse
from typing import Any

import click
import requests

logger = logging.getLogger(__name__)


def capture(
    target_url: str,
    user_agent: str = "archiveis (https://github.com/pastpages/archiveis)",
    proxies: dict[str, str] | None = None,
) -> str:
    """Archive the provided URL using archive.is.

    Args:
        target_url: The URL to capture.
        user_agent: The User-Agent header to send with the web requests.
        proxies: Optional proxies, in the form `requests` accepts, such as
            `{"https": "http://proxy.example.com:8080"}`.

    Returns:
        The URL where the capture is stored.

    Raises:
        Exception: If archive.is does not return a capture URL.

    Examples:
        >>> import archiveis
        >>> archive_url = archiveis.capture("http://www.example.com/")  # doctest: +SKIP
    """
    # The site changes its TLD all the time. Cache what we get currently.
    domain = requests.get("https://archive.is", timeout=120).url

    # Put together the URL that will save our request
    save_url = domain + "submit/"

    # Configure the request headers
    headers = {
        "User-Agent": user_agent,
        "host": urllib.parse.urlparse(domain).netloc,
    }

    # Request a unique identifier for our activity
    logger.debug("Requesting %s", domain)
    get_kwargs: dict[str, Any] = {"allow_redirects": True, "headers": headers}
    if proxies:
        get_kwargs["proxies"] = proxies
    response = requests.get(domain, timeout=120, **get_kwargs)
    response.raise_for_status()

    # It will need to be parsed from the homepage response headers
    html = str(response.content)
    try:
        unique_id = (
            html.split('name="submitid', 1)[1].split('value="', 1)[1].split('"', 1)[0]
        )
        logger.debug("Unique identifier: %s", unique_id)
    except IndexError:
        logger.warning(
            "Unable to extract unique identifier from archive.is. Submitting without it."
        )
        unique_id = None

    # Send the capture request to archive.is with the unique id included
    data = {
        "url": target_url,
        "anyway": 1,
    }
    if unique_id:
        data.update({"submitid": unique_id})

    post_kwargs: dict[str, Any] = {
        "allow_redirects": True,
        "headers": headers,
        "data": data,
    }
    if proxies:
        post_kwargs["proxies"] = proxies

    logger.debug("Requesting %s", save_url)
    response = requests.post(save_url, timeout=120, **post_kwargs)
    response.raise_for_status()

    # There are a couple ways the header can come back
    if "Refresh" in response.headers:
        memento = str(response.headers["Refresh"]).split(";url=")[1]
        logger.debug("Memento from Refresh header: %s", memento)
        return memento
    if "Location" in response.headers:
        memento = response.headers["Location"]
        logger.debug("Memento from Location header: %s", memento)
        return memento
    logger.debug("Memento not found in response headers. Inspecting history.")
    for i, r in enumerate(response.history):
        logger.debug("Inspecting history request #%s", i)
        logger.debug(r.headers)
        if "Location" in r.headers:
            memento = r.headers["Location"]
            logger.debug(
                "Memento from the Location header of %s history response: %s",
                i + 1,
                memento,
            )
            return memento
    # If there's nothing at this point, throw an error
    logger.error("No memento returned by archive.is")
    logger.error("Status code: %s", response.status_code)
    logger.error(response.headers)
    logger.error(response.text)
    raise Exception("No memento returned by archive.is")


@click.command(help="Archives the provided URL using archive.is.")
@click.argument("url")
@click.option("-ua", "--user-agent", help="User-Agent header for the web request")
def cli(url: str, user_agent: str | None) -> None:
    """Archives the provided URL using archive.is.

    Args:
        url: The URL to capture.
        user_agent: Optional User-Agent header for the web request.

    Examples:
        $ archiveis http://www.example.com/
    """
    archive_url = capture(url, user_agent=user_agent) if user_agent else capture(url)
    click.echo(archive_url)


if __name__ == "__main__":
    cli()
