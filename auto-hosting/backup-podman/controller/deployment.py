from .validation import validate_identifier


def create_deployment_plan(student_id , project_id):
    
    errors = []
    
    if not validate_identifier(student_id):
        errors.append("user id is not valid")
    if not validate_identifier(project_id):
        errors.append("project id is not valid")

    if errors:
        raise ValueError(errors)
    
    podName = f"hosting-{student_id}-{project_id}"
    webContainerName = f"web-{student_id}-{project_id}"
    dbContainerName = f"db-{student_id}-{project_id}"
    pathToProject = f"/srv/laravel-projects/{student_id}/{project_id}"

    deploymentPlan = {"pod_name":podName,"web_name":webContainerName,"db_name":dbContainerName,"project_path":pathToProject}

    return deploymentPlan