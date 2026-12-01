#!/usr/bin/env python3
"""Provision a private Bonfire BIU Research Kingdom from a terminal."""

import argparse
import getpass
import json
import os
from pathlib import Path
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import UUID
import warnings
import webbrowser


ORIGIN = "https://bonfirework.org"
KINGDOMS = "/api/biu/research/kingdoms"
TOKEN_VARIABLE = "BONFIRE_BIU_ACCESS_TOKEN"


class QuickstartError(Exception):
    """A brief error suitable for display without server or credential data."""


class DirectRequests(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def reject_non_json_number(value):
    raise ValueError("Non-JSON number")


def load_rubric(path):
    try:
        rubric = json.loads(
            path.read_text(encoding="utf-8-sig"), parse_constant=reject_non_json_number
        )
    except (OSError, ValueError):
        raise QuickstartError("Could not read the rubric as a UTF-8 JSON file.") from None
    if not isinstance(rubric, dict):
        raise QuickstartError("The rubric file must contain a JSON object.")
    return rubric


def request_json(opener, path, payload, stage, *, token=None):
    headers = {"Accept": "application/json", "Content-Type": "application/json", "Origin": ORIGIN}
    if token is not None:
        if not token.isascii() or not token or any(character.isspace() for character in token):
            raise QuickstartError("The BIU access token has an invalid format.")
        headers["Authorization"] = f"Bearer {token}"
    try:
        data = json.dumps(payload, ensure_ascii=False, allow_nan=False).encode("utf-8")
    except (ValueError, UnicodeError):
        raise QuickstartError("The request could not be encoded as UTF-8 JSON.") from None
    request = Request(ORIGIN + path, data=data, headers=headers, method="POST")
    try:
        with opener.open(request, timeout=45) as response:
            result = json.load(response)
    except HTTPError as error:
        code = error.code
        error.close()
        if 300 <= code < 400:
            message = "Bonfire returned a redirect. The request stopped at the configured origin."
        elif code == 429:
            message = "Bonfire is limiting attempts. Retry after a short wait."
        elif stage == "registration" and code == 409:
            message = "The username may already exist. Try again with the existing login."
        elif stage == "registration" and code == 422:
            message = "Check the username and use a password between 8 and 128 characters."
        elif stage == "login" and code == 401:
            message = "BIU login failed. Check your username and password."
        elif stage in ("creation", "rubric update") and code == 401:
            message = "Your BIU session is unavailable or expired. Sign in again."
        elif stage in ("creation", "rubric update") and code == 403:
            message = "This account needs BIU research access to manage a kingdom."
        elif stage == "creation" and code == 409:
            message = "Bonfire found a conflicting kingdom. Check your existing kingdom in Bonfire."
        elif stage == "creation" and code == 422:
            message = "Bonfire rejected the kingdom details or rubric. Check the quickstart format."
        elif stage == "rubric update" and code == 404:
            message = "No kingdom with that identifier is available to this BIU account."
        elif stage == "rubric update" and code == 422:
            message = "Bonfire rejected the rubric. Check the quickstart format."
        else:
            message = f"Bonfire {stage} failed with HTTP {code}."
        raise QuickstartError(message) from None
    except (URLError, OSError):
        raise QuickstartError(f"Could not reach Bonfire during {stage}.") from None
    except ValueError:
        raise QuickstartError(f"Bonfire returned an unreadable {stage} response.") from None
    if not isinstance(result, dict):
        raise QuickstartError(f"Bonfire returned an unreadable {stage} response.")
    return result


def personal_page(identifier):
    return f"{ORIGIN}/#/research?section=kingdom&kingdom={identifier}"


def kingdom_page_url(result):
    try:
        identifier = UUID(result.get("id"))
        supplied_url = urlsplit(result["page_url"])
        route, query = supplied_url.fragment.split("?", 1)
        params = parse_qs(query, strict_parsing=True)
        if (
            supplied_url.scheme != "https"
            or supplied_url.netloc != "bonfirework.org"
            or supplied_url.path not in ("", "/")
            or supplied_url.query
            or route != "/research"
            or params.get("section") != ["kingdom"]
            or params.get("kingdom") != [str(identifier)]
            or set(params) != {"section", "kingdom"}
        ):
            raise ValueError("Unexpected kingdom link")
    except (AttributeError, KeyError, TypeError, ValueError):
        raise QuickstartError("Bonfire returned an invalid personal kingdom link.") from None
    return personal_page(identifier)


def prompt_password(label):
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        try:
            return getpass.getpass(label)
        except getpass.GetPassWarning:
            raise QuickstartError("Use an interactive terminal for a hidden password prompt.") from None


def prompt_username():
    print("BIU username: ", file=sys.stderr, end="", flush=True)
    line = sys.stdin.readline()
    if not line:
        raise EOFError
    return line.strip()


def provision(args, opener):
    rubric = load_rubric(args.rubric) if args.rubric is not None else None
    if args.kingdom is None:
        name = args.name.strip()
        if not name:
            raise QuickstartError("Enter a name for the kingdom.")
        payload = {"name": name}
        if args.description is not None:
            payload["description"] = args.description
        if rubric is not None:
            payload["rubric"] = rubric

    token = os.environ.get(TOKEN_VARIABLE)
    if args.register or args.username is not None or not token:
        username = args.username.strip() if args.username is not None else prompt_username()
        if not username:
            raise QuickstartError("Enter a BIU username.")
        password = prompt_password("New BIU password: " if args.register else "BIU password: ")
        identity = {"username": username, "password": password}
        if args.register:
            if password != prompt_password("Confirm BIU password: "):
                raise QuickstartError("The passwords did not match.")
            path = "/api/biu/research/register"
            stage = "registration"
        else:
            identity["tenant"] = "biu"
            path = "/api/auth/login"
            stage = "login"
        login = request_json(opener, path, identity, stage)
        if login.get("tenant") != "biu":
            raise QuickstartError("This login does not have access to the BIU workspace.")
        token = login.get("token")
        if not isinstance(token, str) or not token:
            raise QuickstartError("Bonfire did not issue a BIU access token.")

    if args.kingdom is not None:
        request_json(opener, f"{KINGDOMS}/{args.kingdom}/rubric-versions", rubric, "rubric update", token=token)
        return personal_page(args.kingdom)

    result = request_json(opener, KINGDOMS, payload, "creation", token=token)
    return kingdom_page_url(result)


def main(argv=None, *, opener=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", nargs="?", help="display name for a new private kingdom")
    parser.add_argument("--kingdom", type=UUID, metavar="UUID", help="publish a rubric version to an existing kingdom")
    parser.add_argument("--username", help="BIU username for terminal login or registration")
    parser.add_argument("--description", help="description of the kingdom")
    parser.add_argument("--rubric", type=Path, help="custom rubric JSON file")
    parser.add_argument("--register", action="store_true", help="create a new BIU research account")
    parser.add_argument("--open", action="store_true", help="open the returned page in your browser")
    args = parser.parse_args(argv)
    if args.kingdom is not None:
        if args.rubric is None or args.name is not None or args.description is not None or args.register:
            parser.error("--kingdom requires --rubric and an existing BIU account")
    elif args.name is None:
        parser.error("enter a name to create your private kingdom")

    try:
        url = provision(args, opener if opener is not None else build_opener(DirectRequests()))
    except QuickstartError as error:
        print(error, file=sys.stderr)
        if args.register:
            print("If the BIU account was created, retry with that login and omit --register.", file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print("Quickstart cancelled.", file=sys.stderr)
        return 1

    print(url, flush=True)
    if args.open:
        try:
            opened = webbrowser.open(url)
        except webbrowser.Error:
            opened = False
        if not opened:
            print("Open the printed link in your browser.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
