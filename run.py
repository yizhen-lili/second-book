from app import create_app
from app.models.auth import *  # 匯入你上面那些 model
app = create_app()

if __name__ == "__main__":
    app.run(debug=True)