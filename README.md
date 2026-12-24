# archiveis

A simple Python wrapper for the [archive.is](http://archive.is/) capturing service.

### Installation

```bash
pip install archiveis
```

### Python Usage

Import it.

```python
import archiveis
```

Capture a URL.

```python
archive_url = archiveis.capture("http://www.example.com/")
```

If a URL has been recently cached, archive.is may return the URL to that page rather
than conduct a new capture.

### Command-line usage

The Python library is also installed as a command-line interface. You can run it from your terminal like so:

```bash
archiveis http://www.example.com/
```

The command has the same options as the Python API, which you can learn about from its help output.

```bash
$ archiveis --help
Usage: archiveis [OPTIONS] URL

  Archives the provided URL using the archive.is capturing service.

Options:
  -ua, --user-agent TEXT  User-Agent header for the web request
  --help                  Show this message and exit.
```

### Contributing

Install dependencies for development. You will need [uv](https://docs.astral.sh/uv/).

```bash
make bootstrap
```

Run the checks and tests. See [CONTRIBUTING.md](CONTRIBUTING.md) for more.

```bash
make verify
```

### Developing the CLI

The command-line interface is implemented using Click and setuptools. After `make bootstrap`, run it from the project environment.

```bash
uv run archiveis --help
```
