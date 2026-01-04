import os
from dotenv import load_dotenv
from flask import Flask ,Response , request
from flask_restx import Api, Resource , Namespace
from flask_session import Session

from pymongo import MongoClient
from bson.json_util import dumps


app = Flask(__name__)

# config
app.config["SECRET_KEY"] = "dev-secret-key"
app.config["SESSION_TYPE"] = "filesystem"
app.config["SESSION_PERMANENT"] = False

# Initialize server-side session
Session(app)

# MongoDB Atlas connection
load_dotenv()

MONGO_URI =  os.getenv("MONGO_URI")

client = MongoClient(MONGO_URI)
db = client["dev"]
templates_collection = db["templates"]


api = Api(app)

# Creating namespace
templates_ns = Namespace(
    "templates",
    description="Template related operations"
)

# Attach namespace to API
api.add_namespace(templates_ns)


@templates_ns.route("/status")
class TemplateStatus(Resource):
    def get(self):
        collections = db.list_collection_names()

        return {
            "message":"Mongo Db connected",
            "collections":collections
        }

@templates_ns.route("/")
class Templates(Resource):
    def get(self):

        query = {}
        # filter by shared 
        shared = request.args.get("shared")
        if shared is not None:
            query["shared"] = shared.lower() == "true"

        # filter by template type
        templatetype = request.args.get("templatetype")
        if templatetype:
            query["templatetype"] = templatetype

        # filter by service provider 
        serviceprovider = request.args.get("serviceprovider")
        if serviceprovider:
            query["serviceproviders"] = serviceprovider

        templates = templates_collection.find(query)

        return Response(
            dumps(templates),
            mimetype="application/json",
            status=200
        )

@templates_ns.route("/<string:pageid>")
class TemplateByPageId(Resource):
    def get(self, pageid):
        template = templates_collection.find_one({"pageid": pageid})

        if not template:
            return {
                "message": "Template not found"
            }, 404

        return Response(
            dumps(template),
            mimetype="application/json",
            status=200
        )


if __name__ == "__main__":
    app.run(debug=True)
