from utils import (generate_id, hash_password, verify_password,
                   is_valid_email, is_valid_password, is_valid_username,
                   get_current_timestamp, InvalidInputError, AuthenticationError)

class User:
    VALID_ROLES = ["customer", "admin"]

    def __init__(self, username, password, email, full_name="", address="",
                 phone="", role="customer", user_id=None, created_at=None,
                 updated_at=None, is_hashed=False):
        if not is_valid_username(username):
            raise InvalidInputError("username", "Must be 3-20 alphanumeric or underscore")
        if not is_valid_email(email):
            raise InvalidInputError("email", "Invalid email format")
        if role.lower() not in self.VALID_ROLES:
            raise InvalidInputError("role", f"Must be one of {self.VALID_ROLES}")
        if is_hashed:
            self.__password = password
        else:
            if not is_valid_password(password):
                raise InvalidInputError("password", "6+ chars, 1 uppercase, 1 digit")
            self.__password = hash_password(password)

        self._user_id   = user_id or generate_id("USR")
        self._username  = username.strip()
        self._email     = email.strip().lower()
        self._full_name = full_name.strip()
        self._address   = address.strip()
        self._phone     = phone.strip()
        self._role      = role.strip().lower()
        self._created_at = created_at or get_current_timestamp()
        self._updated_at = updated_at or get_current_timestamp()

    @property
    def user_id(self):   return self._user_id
    @property
    def username(self):  return self._username
    @property
    def email(self):     return self._email
    @property
    def full_name(self): return self._full_name
    @property
    def address(self):   return self._address
    @property
    def phone(self):     return self._phone
    @property
    def role(self):      return self._role
    @property
    def created_at(self): return self._created_at

    @email.setter
    def email(self, v):
        if not is_valid_email(v):
            raise InvalidInputError("email", "Invalid format")
        self._email = v.strip().lower()

    @full_name.setter
    def full_name(self, v): self._full_name = v.strip()
    @address.setter
    def address(self, v):   self._address = v.strip()
    @phone.setter
    def phone(self, v):     self._phone = v.strip()

    def check_password(self, plaintext):
        return verify_password(plaintext, self.__password)

    def change_password(self, old, new):
        if not self.check_password(old):
            raise AuthenticationError("Current password is incorrect.")
        if not is_valid_password(new):
            raise InvalidInputError("new_password", "6+ chars, 1 uppercase, 1 digit")
        if old == new:
            raise InvalidInputError("new_password", "Must differ from current")
        self.__password = hash_password(new)

    def is_admin(self): return self._role == "admin"

    def update_profile(self, full_name=None, email=None, address=None, phone=None):
        if full_name is not None: self._full_name = full_name.strip()
        if email is not None:
            if not is_valid_email(email):
                raise InvalidInputError("email", "Invalid format")
            self._email = email.strip().lower()
        if address is not None: self._address = address.strip()
        if phone is not None:   self._phone = phone.strip()

    def to_dict(self):
        return {"user_id": self._user_id, "username": self._username,
                "password": self.__password, "email": self._email,
                "full_name": self._full_name, "address": self._address,
                "phone": self._phone, "role": self._role,
                "created_at": self._created_at, "updated_at": self._updated_at}

    @staticmethod
    def from_dict(data):
        return User(username=data["username"], password=data["password"],
                    email=data["email"], full_name=data.get("full_name", ""),
                    address=data.get("address", ""), phone=data.get("phone", ""),
                    role=data.get("role", "customer"), user_id=data.get("user_id"),
                    created_at=data.get("created_at"), updated_at=data.get("updated_at"),
                    is_hashed=True)

    def __str__(self):
        return f"User: {self._username} | Role: {self._role.capitalize()}"
    def __eq__(self, other): return isinstance(other, User) and self._user_id == other._user_id
    def __hash__(self): return hash(self._user_id)
