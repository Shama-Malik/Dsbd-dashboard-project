# Import any dependencies needed to execute SQL queries
import pandas as pd
from .sql_execution import QueryMixin


# Define a class called QueryBase
# Use inheritance to add methods for querying the employee_events database
class QueryBase(QueryMixin):
    """Base class for database queries."""

    # Create a class attribute called `name`
    # set the attribute to an empty string
    name = ""

    # Define a `names` method that receives no passed arguments
    def names(self):
        """Return an empty list by default."""
        return []

    # Define an `event_counts` method that receives an `id` argument
    # This method should return a pandas dataframe
    def event_counts(self, id):
        """Return positive and negative event counts grouped by event_date."""
        query = f"""
            SELECT event_date,
                   SUM(positive_events) AS positive_events,
                   SUM(negative_events) AS negative_events
            FROM {self.name}
            JOIN employee_events
                USING({self.name}_id)
            WHERE {self.name}.{self.name}_id = {id}
            GROUP BY event_date
            ORDER BY event_date
        """
        return pd.read_sql_query(query, self.conn)

    # Define a `notes` method that receives an id argument
    # This function should return a pandas dataframe
    def notes(self, id):
        """Return note_date and note entries for a given employee or team."""
        query = f"""
            SELECT note_date, note
            FROM notes
            JOIN {self.name}
                USING({self.name}_id)
            WHERE {self.name}.{self.name}_id = {id}
            ORDER BY note_date;
        """
        # Execute query and return DataFrame
        with connect(self.db_path) as conn:
            return pd.read_sql_query(query, conn)
