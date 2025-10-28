# Import the QueryBase class
from .query_base import QueryBase

# Import dependencies needed for SQL execution
# from the `sql_execution` module
from .sql_execution import QueryMixin

import pandas as pd


# Define a subclass of QueryBase called Employee
class Employee(QueryBase, QueryMixin):

    # Set the class attribute `name` to the string "employee"
    name = "employee"

    # Define a method called `names` that receives no arguments
    # This method should return a list of tuples from an SQL execution
    def names(self):
        # Query 3
        # Write an SQL query that selects two columns:
        # 1. The employee's full name
        # 2. The employee's id
        # This query should return the data for all employees in the database
        return self.execute_query(f"""
            SELECT full_name, id
            FROM {self.name}
        """)

    # Define a method called `username` that receives an `id` argument
    # This method should return a list of tuples from an SQL execution
    def username(self, id):
        # Query 4
        # Write an SQL query that selects an employee's full name
        # Use f-string formatting and a WHERE filter to only return
        # the full name of the employee with an id equal to the id argument
        return self.execute_query(f"""
            SELECT full_name
            FROM {self.name}
            WHERE id = {id}
        """)

    # Below is a method with an SQL query
    # This SQL query generates the data needed for the machine learning model.
    # Without editing the query, alter this method so that when it is called,
    # a pandas dataframe is returned containing the execution of the SQL query
    def model_data(self, id):
        query = f"""
            SELECT SUM(positive_events) AS positive_events,
                   SUM(negative_events) AS negative_events
            FROM {self.name}
            JOIN employee_events
                USING({self.name}_id)
            WHERE {self.name}.{self.name}_id = {id}
        """
        # Execute query and return as DataFrame
        return pd.read_sql_query(query, self.conn)
