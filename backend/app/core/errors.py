class AppError(Exception):
    pass


ERROR_MESSAGES = {
    "overview_unavailable": "Overview data is unavailable",
    "plot_not_found": "Plot not found",
    "plot_not_available": "Plot is not available for application",
    "duplicate_application": "Duplicate application for this plot",
    "invalid_status": "Invalid plot status filter",
}
