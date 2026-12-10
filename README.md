an implementation of a functionalble profileservice for a supposed trail application that can handle different users and their privileges and it can perform like five crud procedures through the endpoints of it`s backend and communicate with the database that handles credentials like usrname, email, with passwords which goes through the given university authencator for verifications. Basic components used during development include	Python, FastAPI, SQL Server, Docker.

## Deployment using Docker Compose

### Prerequisites

- Docker Desktop with Docker Compose
- Microsoft SQL Server
- Configured ProfileService database
- SQL Server authentication enabled

### Setup instructions

1. Import `ProfileService_CW2.sql` into SQL Server, adjusting database file paths if necessary.
2. Configure a restricted SQL Server login for the application.
3. Copy `.env.example` to `.env`.
4. Update the environment variables with the appropriate database connection details.
5. Start the application:

   `docker compose up -d`

6. Access the Swagger API documentation:

   http://localhost:8000/docs

### Stop the application

`docker compose down`

### Docker Hub image

`bscs2509235/profileservice:1.0`

The application requires an externally configured SQL Server instance. Docker Compose manages the application container but does not automatically provision the database.