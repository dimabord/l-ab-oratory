# l(A/B)oratory
by Dima Bordiugov

Break your A/B tests before production does.

A toolbox for simulating A/B testing techniques on different metric distributions and
uplifts, to see when each technique works and when it misleads. All data is synthetic.

**Status:** early development. The app starts, but there is no simulator yet. A description
of the methodology will follow.

## Run

    pip install -r requirements.txt
    uvicorn app.main:app --reload

Open http://127.0.0.1:8000. The API reference is at `/docs`.

To run the tests: `pip install -r requirements-dev.txt`, then `pytest`.

## Structure

    app/
      main.py      creates the FastAPI app and serves the web page
      api/         HTTP routes
      services/    use cases, such as running a scenario
      domain/      stats engine: distributions, uplifts, tests, simulation
      infra/       reading scenarios, saving results
      web/         HTML, CSS and JavaScript
    scenarios/     scenario YAML files
    tests/

## Licence
Code: [MIT](LICENSE). Text and figures: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
