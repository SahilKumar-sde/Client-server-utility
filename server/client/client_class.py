import requests

class ClientUtility:
    def__init__(self,server_url):
        self.server_url=server_url

    def send_file(self,file,message):
        files={'file':file}
        data={'message':message}
        response=request.post(self.server_url,files=files,data=data)
        return response.json()    