from app import create_app
factory_app=create_app()

if __name__=="__main__":
    factory_app.run(debug=True)