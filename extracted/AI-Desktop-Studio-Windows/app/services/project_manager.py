"""
AI Desktop Studio — Project & File System Workspace Manager
Handles disk persistence, project file updates, and ZIP archiving.
"""

import os
import io
import zipfile
import uuid
from typing import Dict, Any, List
from pathlib import Path
from ..core.config import PROJECTS_DIR
from ..core.database import db

class ProjectManager:
    @staticmethod
    def create_or_update_project(name: str, description: str, files: Dict[str, str], prompt: str, project_id: str = "") -> str:
        p_id = project_id if project_id else f"proj_{uuid.uuid4().hex[:10]}"
        
        # Save to SQLite
        db.save_project(p_id, name, description, files, prompt)
        
        # Save to disk workspace
        proj_folder = PROJECTS_DIR / p_id
        proj_folder.mkdir(parents=True, exist_ok=True)
        
        for file_path, content in files.items():
            full_file_path = proj_folder / file_path
            full_file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(full_file_path, "w", encoding="utf-8") as f:
                f.write(content)

        return p_id

    @staticmethod
    def export_project_to_zip(files: Dict[str, str], output_zip_path: str) -> str:
        """Creates a clean ZIP archive of all project files."""
        with zipfile.ZipFile(output_zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for filepath, content in files.items():
                zf.writestr(filepath, content)
        return output_zip_path

    @staticmethod
    def get_all_projects() -> List[Dict[str, Any]]:
        return db.get_all_projects()

    @staticmethod
    def delete_project(project_id: str):
        db.delete_project(project_id)
        proj_folder = PROJECTS_DIR / project_id
        if proj_folder.exists():
            import shutil
            shutil.rmtree(proj_folder, ignore_errors=True)

project_mgr = ProjectManager()
