from fastapi import Request


def get_orito_agent(request: Request):
    return request.app.state.agent_orito


def get_inventario_agent(request: Request):
    return request.app.state.agent_inventario


def get_exportaciones_agent(request: Request):
    return request.app.state.agent_exportaciones
