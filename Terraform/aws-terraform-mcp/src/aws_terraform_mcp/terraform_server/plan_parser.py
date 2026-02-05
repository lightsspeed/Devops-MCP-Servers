"""Parser for Terraform JSON plans."""

from typing import Dict, Any, List, Optional


class TerraformPlanParser:
    """Parser for Terraform plan JSON output."""
    
    @staticmethod
    def parse_plan(plan_json: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse Terraform plan JSON.
        
        Args:
            plan_json: Terraform plan in JSON format (from terraform show -json)
            
        Returns:
            Parsed plan with resource changes
        """
        resource_changes = plan_json.get("resource_changes", [])
        
        summary = {"add": 0, "change": 0, "destroy": 0, "no_op": 0}
        resources = []
        
        for change in resource_changes:
            action = TerraformPlanParser._get_action(change)
            
            # Update summary
            if action == "create":
                summary["add"] += 1
            elif action == "update":
                summary["change"] += 1
            elif action == "delete":
                summary["destroy"] += 1
            elif action == "no-op":
                summary["no_op"] += 1
            
            # Extract resource details
            resource_info = {
                "address": change.get("address"),
                "action": action,
                "type": change.get("type"),
                "name": change.get("name"),
                "provider_name": change.get("provider_name"),
                "attributes": TerraformPlanParser._extract_attributes(change)
            }
            
            resources.append(resource_info)
        
        return {
            "summary": summary,
            "resources": resources,
            "terraform_version": plan_json.get("terraform_version"),
            "format_version": plan_json.get("format_version")
        }
    
    @staticmethod
    def _get_action(change: Dict[str, Any]) -> str:
        """
        Get the action for a resource change.
        
        Args:
            change: Resource change object
            
        Returns:
            Action string (create, update, delete, replace, no-op)
        """
        actions = change.get("change", {}).get("actions", [])
        
        if not actions:
            return "no-op"
        
        # Handle multiple actions (e.g., delete + create = replace)
        if "delete" in actions and "create" in actions:
            return "replace"
        elif "create" in actions:
            return "create"
        elif "update" in actions:
            return "update"
        elif "delete" in actions:
            return "delete"
        else:
            return "no-op"
    
    @staticmethod
    def _extract_attributes(change: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract relevant attributes from resource change.
        
        Args:
            change: Resource change object
            
        Returns:
            Dictionary of attributes
        """
        change_data = change.get("change", {})
        after = change_data.get("after", {})
        after_unknown = change_data.get("after_unknown", {})
        
        # Merge known and unknown attributes
        attributes = {}
        
        if after:
            attributes.update(after)
        
        # Mark unknown attributes
        if after_unknown:
            for key, value in after_unknown.items():
                if value is True:
                    attributes[key] = "<computed>"
        
        return attributes
    
    @staticmethod
    def get_resources_by_type(
        parsed_plan: Dict[str, Any],
        resource_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get resources filtered by type.
        
        Args:
            parsed_plan: Parsed plan from parse_plan()
            resource_type: Optional resource type filter (e.g., 'aws_instance')
            
        Returns:
            List of matching resources
        """
        resources = parsed_plan.get("resources", [])
        
        if resource_type:
            return [r for r in resources if r.get("type") == resource_type]
        
        return resources
    
    @staticmethod
    def get_resources_by_action(
        parsed_plan: Dict[str, Any],
        action: str
    ) -> List[Dict[str, Any]]:
        """
        Get resources filtered by action.
        
        Args:
            parsed_plan: Parsed plan from parse_plan()
            action: Action filter (create, update, delete, replace)
            
        Returns:
            List of matching resources
        """
        resources = parsed_plan.get("resources", [])
        return [r for r in resources if r.get("action") == action]
