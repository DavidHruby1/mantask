import pytest
from pydantic import ValidationError

from backend.app.schemas.bootstrap import BootstrapSetup


@pytest.mark.parametrize("field", ["first_name", "last_name"])
@pytest.mark.parametrize("name", ["", "     ", "a" * 51])
def test_bootstrap_rejects_invalid_person_name(field, name):
    data = {
        "first_name": "David",
        "last_name": "Hrubý",
        "email": "hrubyd74@gmail.com",
        "password": "abcd12345efg",
        "organization_name": "Org-name",
        "team_name": "Team-name",
        "bootstrap_secret": "qwertyuiopasdfghjklzxcvbnm1234567890",
    }
    data[field] = name

    with pytest.raises(ValidationError):
        BootstrapSetup(**data)


@pytest.mark.parametrize("field", ["first_name", "last_name"])
def test_bootstrap_requires_person_name(field):
    data = {
        "first_name": "David",
        "last_name": "Hrubý",
        "email": "hrubyd74@gmail.com",
        "password": "abcd12345efg",
        "organization_name": "Org-name",
        "team_name": "Team-name",
        "bootstrap_secret": "qwertyuiopasdfghjklzxcvbnm1234567890",
    }
    del data[field]

    with pytest.raises(ValidationError):
        BootstrapSetup(**data)


def test_bootstrap_strips_person_name():
    bootstrap = BootstrapSetup(
        first_name=" Anna Marie  ",
        last_name=" Nováková-Hrubá ",
        email="hrubyd74@gmail.com",
        password="abcd12345efg",
        organization_name="Org-name",
        team_name="Team-name",
        bootstrap_secret="qwertyuiopasdfghjklzxcvbnm1234567890"
    )
    assert bootstrap.first_name == "Anna Marie"
    assert bootstrap.last_name == "Nováková-Hrubá"


def test_bootstrap_lowercases_email():
    bootstrap = BootstrapSetup(
        first_name="David",
        last_name="Hrubý",
        email="John.Doe@Example.com",
        password="abcd12345efg",
        organization_name="Org-name",
        team_name="Team-name",
        bootstrap_secret="qwertyuiopasdfghjklzxcvbnm1234567890"
    )
    assert bootstrap.email == "john.doe@example.com"


@pytest.mark.parametrize("password", ["abcd 1234", "abcd1234\u20ac"])
def test_bootstrap_rejects_invalid_password(password):
    with pytest.raises(ValidationError):
        BootstrapSetup(
            first_name="David",
        last_name="Hrubý",
            email="hrubyd74@gmail.com",
            password=password,
            organization_name="Org-name",
            team_name="Team-name",
            bootstrap_secret="qwertyuiopasdfghjklzxcvbnm1234567890"
        )


def test_bootstrap_accepts_valid_password():
    bootstrap = BootstrapSetup(
        first_name="David",
        last_name="Hrubý",
        email="hrubyd74@gmail.com",
        password="Abcd1234=_",
        organization_name="Org-name",
        team_name="Team-name",
        bootstrap_secret="qwertyuiopasdfghjklzxcvbnm1234567890"
    )
    assert bootstrap.password == "Abcd1234=_"


@pytest.mark.parametrize(
    ("field", "name"),
    [
        ("team_name", "   "),
        ("organization_name", "Org/name"),
        ("team_name", "Team/name"),
    ],
)
def test_bootstrap_rejects_invalid_organization_or_team_name(field, name):
    data = {
        "first_name": "David",
        "last_name": "Hrubý",
        "email": "hrubyd74@gmail.com",
        "password": "abcd12345efg",
        "organization_name": "Org-name",
        "team_name": "Team-name",
        "bootstrap_secret": "qwertyuiopasdfghjklzxcvbnm1234567890",
    }
    data[field] = name

    with pytest.raises(ValidationError):
        BootstrapSetup(**data)


def test_bootstrap_strips_valid_organization_and_team_names():
    bootstrap = BootstrapSetup(
        first_name="David",
        last_name="Hrubý",
        email="hrubyd74@gmail.com",
        password="abcd12345efg",
        organization_name=" Mandík, a.s. ",
        team_name=" Team, a.s. ",
        bootstrap_secret="qwertyuiopasdfghjklzxcvbnm1234567890"
    )
    assert bootstrap.organization_name == "Mandík, a.s."
    assert bootstrap.team_name == "Team, a.s."
