# Custom UI

The platform will use a custom browser UI backed by FastAPI. Streamlit is intentionally excluded from this project.

The UI will begin as a small static HTML, CSS, and JavaScript application served by the API. It will later grow into a component-based frontend if the dashboard needs become more complex.

The first screens will be:

- Evaluation run overview
- Run comparison and regression status
- Trace detail view
- Dataset and application views

The UI must consume documented API endpoints rather than importing Python internals.
