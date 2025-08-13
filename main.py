import os, requests, time
from dotenv import load_dotenv

load_dotenv()
clientID = os.getenv('clientID')
clientSecret = os.getenv('clientSecret')

class SpotifyAPI():
    def __init__(self,):

        self.header = {'Content-Type': 'application/x-www-form-urlencoded'}
        self.payload = {
            'grant_type': 'client_credentials',
            'client_id': clientID,
            'client_secret': clientSecret,
        }


        self.token, self.tokenTime = self.__initToken() 

    def __initToken(self):
        r = requests.post('https://accounts.spotify.com/api/token', headers = self.header, data=self.payload)

        if not r.ok:
            raise Exception('No token for you :(')

        return r.json()['access_token'], time.time()
        
    def getToken(self):
        if time.time() - self.tokenTime >= 3600:
            self.token, self.tokenTime = self.__initToken()

        return self.token

    def getPlaylists(self, user_id):
        token = self.getToken()
        h = {'Authorization': f'Bearer {token}'}

        def makeRequest(url = f'https://api.spotify.com/v1/users/{user_id}/playlists', h = h):
            r = requests.get(url, headers = h)

            if not r.ok:
                if r.status_code == 401:#bad api token
                    token = self.getToken()
                    h['Authorization'] = f'Bearer {token}'
                    r = requests.get(url, headers = h)
                    #retry with new token once then raise error if still bad
                    if not r.ok:
                        r.raise_for_status()
                else:
                    r.raise_for_status()

            return r.json()

        playlists = [] 
        json = makeRequest() 
        playlists.extend(json['items'])
        while json['next']:
            print(json['next'])
            json = makeRequest(json['next'])


            playlists.extend(json['items'])

        for p in playlists:
            print(p['name'])





api = SpotifyAPI()
api.getPlaylists('jacksowe000')

