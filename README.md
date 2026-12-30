# user-config-lookup

Emails people a link to edit their WATcloud config. The link opens the form on
the WATcloud website, pre-filled with the current config.

| Endpoint | Sends links for |
| --- | --- |
| `POST /send-edit-link` | the user with this contact email |
| `POST /send-affiliation-edit-link` | every affiliation (team) with this contact email |

Affiliation links expire after 7 days: a team's contacts and WATcloud all edit
the same entry, so an old link would undo newer changes.

The request body is `{"email_address": "<EMAIL>"}`. The response is the same
whether or not the email address is known.

## Local Setup

Get all users from the WATO infra config (code example below) and direct the
output to `user_directory.json`. Place the file in the root of this repo,
under the path `./data/user_directory.json`

```py
# see infra config repo for examples of how to use `get_all_users`
import get_all_users
import json
print(json.dumps(get_all_users(), sort_keys=True))
```

To send affiliation edit links as well, put the affiliations in
`./data/affiliation_directory.json`, keyed by file name without the extension.

```json
{"my-team": {"name": "My Team", "contact_emails": ["lead@example.com"]}}
```

Note that an env file is also required to run the app locally.
It should look like the example below and be placed in `./.env`.

```
EMAIL_ADDRESS=<EMAIL>
EMAIL_PASSWORD=<PASSWORD>
SENTRY_DSN=<DSN>
```

The values of these variables can be found in the WATO infra config.

## Running the program

Running the container:

```bash
docker compose up --build
```

Stopping the container:

```bash
docker compose down
```

Make sure to forward the port `5500` from the VM to your local computer!
