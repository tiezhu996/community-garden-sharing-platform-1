class AppError(Exception):
    """业务异常，携带 HTTP 状态码与错误码，供接口层统一转换。"""

    def __init__(self, message: str, *, status_code: int = 400, code: str = "bad_request"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code


ERROR_MESSAGES = {
    "overview_unavailable": "Overview data is unavailable",
    "plot_not_found": "地块不存在",
    "plot_not_available": "该地块当前不可认养",
    "already_adopted": "您已申请过该地块，请勿重复申请",
    "invalid_status_filter": "无效的地块状态筛选值",
}
