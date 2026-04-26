from typing import Any

from fastapi.encoders import jsonable_encoder
from fastapi.openapi.docs import _html_safe_json, swagger_ui_default_parameters
from starlette.responses import HTMLResponse


def get_swagger_ui_html_multi(
    *,
    title: str,
    swagger_ui_parameters: dict[str, Any] | None = None,
    swagger_js_url: str = "https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js",
    swagger_standalone_preset_js_url: str = "https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-standalone-preset.js",
    swagger_css_url: str = "https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css",
    swagger_favicon_url: str = "https://fastapi.tiangolo.com/img/favicon.png",
) -> HTMLResponse:
    current = swagger_ui_default_parameters.copy()
    if swagger_ui_parameters:
        current.update(swagger_ui_parameters)
    if current.get("urls"):
        current["layout"] = "StandaloneLayout"

    config_lines = [
        f"{_html_safe_json(key)}: {_html_safe_json(jsonable_encoder(value))},\n"
        for key, value in current.items()
    ]

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link type="text/css" rel="stylesheet" href="{swagger_css_url}">
    <link rel="shortcut icon" href="{swagger_favicon_url}">
    <title>{title}</title>
    </head>
    <body>
    <div id="swagger-ui"></div>
    <script src="{swagger_js_url}"></script>
    <script src="{swagger_standalone_preset_js_url}"></script>
    <script>
    const ui = SwaggerUIBundle({{
        {"".join(config_lines)}
        presets: [
            SwaggerUIBundle.presets.apis,
            SwaggerUIStandalonePreset
        ],
    }})
    </script>
    </body>
    </html>
    """
    return HTMLResponse(html)
