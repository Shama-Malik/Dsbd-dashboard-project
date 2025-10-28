from fasthtml.common import *  # noqa: F403
import matplotlib.pyplot as plt

# Import QueryBase, Employee, Team from employee_events
from employee_events.query_base import QueryBase
from employee_events.employee import Employee
from employee_events.team import Team

# import the load_model function from the utils.py file
from utils import load_model

"""
Below, we import the parent classes
you will use for subclassing
"""
from base_components import (  # noqa: E402
    Dropdown,
    BaseComponent,
    Radio,
    MatplotlibViz,
    DataTable,
)
from combined_components import FormGroup, CombinedComponent


# Create a subclass of base_components/dropdown called ReportDropdown
class ReportDropdown(Dropdown):
    """Dropdown menu for selecting reports."""

    def build_component(self, id=None, name=None, model=None):  # noqa: D401
        """Override build_component to set the label."""
        self.label = model.name
        return super().build_component(id=id, name=name, model=model)

    def component_data(self, model=None):  # noqa: D401
        """Return employee/team names and IDs for the dropdown."""
        return model.names()


# Create a subclass of base_components/BaseComponent called Header
class Header(BaseComponent):
    """Header displaying the model name."""

    def build_component(self, model=None, **kwargs):
        """Return a heading displaying the model name."""
        return H1(model.name)  # noqa: F405


# Create a subclass of base_components/MatplotlibViz called LineChart
class LineChart(MatplotlibViz):
    """Visualize cumulative event counts as a line chart."""

    def visualization(self, model=None, asset_id=None):  # noqa: D401
        """Generate cumulative positive/negative event count chart."""
        df = model.event_counts(asset_id)
        df = df.fillna(0).set_index("event_date").sort_index().cumsum()
        df.columns = ["Positive", "Negative"]

        fig, ax = plt.subplots(figsize=(6, 4))
        df.plot(ax=ax)

        self.set_axis_styling(
            ax=ax, border_color="black", font_color="black"
        )
        ax.set_title("Event Counts Over Time")
        ax.set_xlabel("Day")
        ax.set_ylabel("Cumulative Events")

        return fig


# Create a subclass of base_components/MatplotlibViz called BarChart
class BarChart(MatplotlibViz):
    """Bar chart showing model prediction probability."""

    predictor = load_model()

    def visualization(self, model=None, asset_id=None):  # noqa: D401
        """Generate risk prediction bar chart."""
        data = model.model_data(asset_id)
        probs = self.predictor.predict_proba(data)
        probs = probs[:, 1]

        if model.name == "team":
            pred = probs.mean()
        else:
            pred = probs[0]

        fig, ax = plt.subplots(figsize=(4, 2))
        ax.barh([""], [pred])
        ax.set_xlim(0, 1)
        ax.set_title("Predicted Recruitment Risk", fontsize=20)

        self.set_axis_styling(ax=ax, border_color="black", font_color="black")
        return fig


# Create a subclass of combined_components/CombinedComponent called Visualizations
class Visualizations(CombinedComponent):
    """Combined visualizations for the dashboard."""

    children = [LineChart(), BarChart()]
    outer_div_type = Div(cls="grid")  # noqa: F405


# Create a subclass of base_components/DataTable called NotesTable
class NotesTable(DataTable):
    """Data table displaying notes for employees or teams."""

    def component_data(self, model=None, entity_id=None):
        """Return notes for the given entity."""
        return model.notes(entity_id)


# Dashboard filters (unchanged)
class DashboardFilters(FormGroup):
    """Top filters for selecting report type and entity."""

    id = "top-filters"
    action = "/update_data"
    method = "POST"

    children = [
        Radio(
            values=["Employee", "Team"],
            name="profile_type",
            hx_get="/update_dropdown",
            hx_target="#selector",
        ),
        ReportDropdown(id="selector", name="user-selection"),
    ]


# Create a subclass of CombinedComponents called Report
class Report(CombinedComponent):
    """Main dashboard report layout."""

    children = [
        Header(),
        DashboardFilters(),
        Visualizations(),
        NotesTable(),
    ]


# Initialize a fasthtml app
app = FastHTML()  # noqa: F405

# Initialize the `Report` class
report = Report()


# Create a route for root path
@app.get("/")
def home():
    """Root dashboard view."""
    return report(1, Employee())


# Employee report route
@app.get("/employee/{employee_id}")
def employee_view(employee_id: str):
    """Return dashboard for a specific employee."""
    return report(employee_id, Employee())


# Team report route
@app.get("/team/{team_id}")
def team_view(team_id: str):
    """Return dashboard for a specific team."""
    return report(team_id, Team())


# Keep the below code unchanged!
@app.get("/update_dropdown{r}")
def update_dropdown(r):
    dropdown = DashboardFilters.children[1]
    print("PARAM", r.query_params["profile_type"])
    if r.query_params["profile_type"] == "Team":
        return dropdown(None, Team())
    elif r.query_params["profile_type"] == "Employee":
        return dropdown(None, Employee())


@app.post("/update_data")
async def update_data(r):
    from fasthtml.common import RedirectResponse  # noqa: E402

    data = await r.form()
    profile_type = data._dict["profile_type"]
    selected_id = data._dict["user-selection"]

    if profile_type == "Employee":
        return RedirectResponse(f"/employee/{selected_id}", status_code=303)
    elif profile_type == "Team":
        return RedirectResponse(f"/team/{selected_id}", status_code=303)


serve()  # noqa: F405
