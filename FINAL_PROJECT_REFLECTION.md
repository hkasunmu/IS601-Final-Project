# IS601 Final Project Reflection - Calculation Reports and Statistics

For my final project, I decided to build on the calculator application that I worked on in Module 14. Instead of starting a new project, I added a reporting feature that shows users statistics about their saved calculations. I wanted the feature to be useful while also connecting what I learned about FastAPI, SQLAlchemy, PostgreSQL, JavaScript, and testing.

The new report lets a logged-in user see the total number of saved calculations, the average result, and which operation they have used most often. It also displays the number of additions, subtractions, multiplications, and divisions. I made sure the report uses the database and only returns calculations belonging to the logged-in user.

One important part of this assignment was understanding how the backend and frontend work together. The FastAPI route reads the saved information from PostgreSQL, the reporting logic calculates the statistics, and JavaScript displays them on the dashboard. I also included unit tests, database integration tests, and a Playwright test so I can check more than just whether the page looks correct.

This project helped me see how the different parts of a web application fit together. I still have to pay close attention to errors and testing, but I understand more now about building a feature from the database all the way to the user interface. It also reminded me why security and automated tests matter, especially when users have their own personal data.

**Before submitting:** Update this reflection with one specific problem you encountered and how you solved it, and report the actual final passing test count and GitHub Actions status after verification.
