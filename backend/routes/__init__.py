def register_routes(app):
    from routes.chat_routes import chat_bp
    from routes.admin_routes import admin_bp
    from routes.analytics_routes import analytics_bp
    app.register_blueprint(chat_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(analytics_bp)
