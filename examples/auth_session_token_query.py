import requests
import json

from omero.cli import cli_login
from omero.gateway import BlitzGateway

"""
The example illustrates how to log in using an OMERO session id"""

# SERVER = "http://134.36.5.37/"
SERVER = "https://idr-testing.openmicroscopy.org/"


with cli_login() as cli:
    conn = BlitzGateway(client_obj=cli._client)
    session_id = conn._getSessionId()
    print("Session ID:", session_id)

    jwt_token = "<token>"
    check_token = f"{SERVER}searchengine/auth/verify_token/"
    auth_url = f"{SERVER}searchengine/auth/login"

    # data = {"session_id": session_id, "data_source": "nightshade"}
    # We can use the default data source...
    data = {"session_id": session_id}

    response = requests.post(auth_url, json=data)
    # extract the token from the response
    print("Auth response:", response.text)
    jwt_token = response.json()

    print("Token json:", jwt_token)
    # create the Authorization to be sent with each request
    # to allow the user to search the data
    head = {
        "Authorization": f"Bearer {jwt_token.get('token')}",
        "Content-Type": "application/json",
    }
    # list available data sources
    response = requests.get(f"{SERVER}searchengine/api/v1/resources/data_sources/", headers=head)
    # {"idr":{"Public":true},"nightshade":{"Public":false}}
    print("Available data sources:", response.json())

    
    response = requests.get(check_token, headers=head)
    # {"nightshade":{"data_source":"nightshade",
    # "is_admin":false,"is_expired":false,"is_valid":true,
    # "user_groups":{"1102":{"name":"PUBLIC"},"3":{"name":"Swedlow Lab"},"4":{"name":"Swedlow Lab OMERO"}},"user_id":16}}
    print(response.text)
    # search url
    query_url = f"{SERVER}searchengine/api/v1/resources/image/searchannotation/"
    # query the images for "cell line=hela"
    query = {
        "query_details": {
            "and_filters": [{"name": "cell line", "value": "hela", "operator": "equals"}],
            "or_filters": [],
            "case_sensitive": False,
        }
    }


    def get_results(resp):
        """
        extract the results from the response
        """
        res = resp.text
        try:
            returned_results = json.loads(res)
            print("Returned results:", returned_results)
            total_results = returned_results["results"]["size"]
            print("Total image:", total_results)
            """
            Please refer to this example
                pagination_searchannotation.py
            to extract the full results and use pagination to get the full results
            """

        except Exception as e:
            print("Error %s" % e)
            print(res)


    # call without token will return error message
    resp = requests.post(query_url, data=json.dumps(query))
    get_results(resp)
    # call with the token, it will return the user results
    resp = requests.post(query_url, data=json.dumps(query), headers=head)
    get_results(resp)

    # Finally, test with URL from testing sheet 
    # https://docs.google.com/document/d/1brShq89DrNLagJGiwlhkcNyr-omPQSSZP-wL_Dc4UXY/edit?tab=t.0

    # http://134.36.5.37/searchengine//api/v1/resources/image/search/?key=um%2Fmin&value=2.31&data_source=nightshade&random_results=0

    resp = requests.get(f"{SERVER}searchengine/api/v1/resources/image/search/?key=um%2Fmin&value=2.31&data_source=nightshade&random_results=0", headers=head)

    try:
        test_results = resp.json()
        print("Parsed search results:", test_results)
        result_list = test_results.get("results", {}).get("results", [])
        print("Search returned results:", len(result_list))
        for result in result_list:
            print("Result:", result.get("id", "NO ID"), result.get("name", "NO NAME"))
    except Exception as e:
        print("Error parsing search results:", e)
        print(resp.text)

    resp = requests.get(f"{SERVER}searchengine/api/v1/resources/image/search/?key=um%2Fmin&value=2.31&data_source=nightshade&random_results=0")
    print("Search response without token:", resp.text)
    
