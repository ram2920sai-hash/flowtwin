"""Serve the existing FlowTwin interface through a Streamlit component."""
import os
import re
import shutil
import tempfile
from pathlib import Path

import streamlit as st
from streamlit.components.v1 import declare_component

ROOT = Path(__file__).resolve().parent
API_PATH = re.compile(
    r"/api/(?:session|health|register|login|logout|profile|password|simulate"
    r"|scenarios(?:/[0-9]+(?:/export)?)?|meals(?:/[0-9]+(?:/attendance)?)?"
    r"|feedback(?:/[0-9]+)?)"
)


@st.cache_resource
def setup():
    from app import Base, app

    Base.metadata.create_all(app.extensions["engine"])
    directory = tempfile.TemporaryDirectory(prefix="flowtwin-component-")
    component_dir = Path(directory.name)
    shutil.copytree(ROOT / "static", component_dir, dirs_exist_ok=True)
    for name in ("index.html", "app.js", "style.css"):
        target = component_dir / name
        source = target.read_text(encoding="utf-8").replace("/static/", "./")
        if name == "index.html":
            source = source.replace(
                '<script type="module" src="./app.js"></script>',
                '<script defer src="./streamlit-bridge.js"></script>',
            )
        target.write_text(source, encoding="utf-8")
    shutil.copy2(ROOT / "streamlit-bridge.js", component_dir)
    return app, declare_component("flowtwin", path=str(component_dir)), directory


def respond(client, request, client_ip):
    request_id = request["id"]
    path = request.get("path")
    method = request.get("method")
    body = request.get("body")
    csrf = request.get("csrf")
    if (
        not isinstance(path, str) or not API_PATH.fullmatch(path)
        or method not in ("GET", "POST", "PATCH", "DELETE")
        or (body is not None and (not isinstance(body, str) or len(body) > 100000))
        or (csrf is not None and (not isinstance(csrf, str) or not re.fullmatch(r"[0-9a-f]{0,64}", csrf)))
    ):
        return {"id": request_id, "status": 400, "body": '{"error":"Invalid request."}'}

    headers = {"Content-Type": "application/json"}
    if csrf:
        headers["X-CSRF-Token"] = csrf
    response = client.open(
        path, method=method, data=body, headers=headers, base_url="https://localhost",
        environ_overrides={"REMOTE_ADDR": client_ip or "127.0.0.1"},
    )
    return {
        "id": request_id,
        "status": response.status_code,
        "body": response.get_data(as_text=True),
        "contentType": response.content_type,
        "attachment": response.headers.get("Content-Disposition", ""),
    }


def main():
    st.set_page_config(page_title="FlowTwin | Sai University", layout="wide")
    st.html("""
        <style>
        [data-testid="stMainBlockContainer"] {
            max-width: none;
            padding-inline: 0;
            padding-block-start: 0;
        }
        [data-testid="stHeader"] {
            display: none;
        }
        </style>
    """)
    deployment = bool(os.getenv("STREAMLIT_SHARING_MODE")) or os.getenv("APP_ENV") == "production"
    if deployment and (not os.getenv("DATABASE_URL") or not os.getenv("SECRET_KEY")):
        st.error("Set DATABASE_URL and SECRET_KEY in the app's deployment secrets.")
        st.stop()

    try:
        app, component, _ = setup()
    except Exception:
        st.error("FlowTwin could not initialize its database. Check the app configuration and database connection.")
        st.stop()

    if "flowtwin_client" not in st.session_state:
        st.session_state.flowtwin_client = app.test_client()
    last_reply = st.session_state.get("flowtwin_reply")
    request = component(reply=last_reply, key="flowtwin_ui", default=None)
    if (
        isinstance(request, dict)
        and isinstance(request.get("id"), str)
        and re.fullmatch(r"[0-9a-f-]{36}", request["id"])
        and (not last_reply or last_reply["id"] != request["id"])
    ):
        st.session_state.flowtwin_reply = respond(
            st.session_state.flowtwin_client, request, getattr(st.context, "ip_address", None)
        )
        st.rerun()


if __name__ == "__main__":
    main()
