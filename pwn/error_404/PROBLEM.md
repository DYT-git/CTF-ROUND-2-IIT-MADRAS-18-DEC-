# ERROR 404!

- **Category:** pwn
- **Points:** 189
- **Target:** nc 34.14.161.157 5001
- **Flag Format:** Shaastra{...}
- **Attachments:** err
- **Hints:** None

## Description

We found an internal authentication gate, but every time we try to log in with our username, the server just throws an ERROR 404! and shuts us out. Apparently only an administrator with the right access level can retrieve the secret file.

Download the attached binary (err) to inspect how it works locally, then connect to the live service to get the flag.
