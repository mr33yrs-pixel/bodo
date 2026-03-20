import json
import re
from pathlib import Path
from typing import Dict, Any, Optional
import yaml # Note: We need PyYAML, let's just parse the frontmatter manually or use pyyaml

def load_json(filepath: str | Path) -> Dict[str, Any]:
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def parse_skill_md(filepath: str | Path) -> Dict[str, Any]:
    """
    Parses a SKILL.md file which contains YAML frontmatter and Markdown body.
    Returns a dictionary with 'metadata' and 'content' (the prompt).
    """
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"SKILL.md file not found: {path}")
        
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    # Extract YAML frontmatter
    metadata = {}
    body = content
    
    frontmatter_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
    if frontmatter_match:
        frontmatter_text = frontmatter_match.group(1)
        body = content[frontmatter_match.end():]
        # Extremely basic YAML parser for the required fields
        # Better to install PyYAML if complex, but regex works for now or simple split
        try:
            import yaml
            metadata = yaml.safe_load(frontmatter_text)
        except ImportError:
            # Fallback naive parsing
            for line in frontmatter_text.split('\n'):
                if ':' in line:
                    k, v = line.split(':', 1)
                    k = k.strip()
                    v = v.strip()
                    if v.startswith('-'): # It's a list, simplify it
                        continue # We'll just rely on pyyaml installation later
                    metadata[k] = v
                    
    return {
        "metadata": metadata,
        "prompt": body.strip()
    }

def read_markdown_file(filepath: str | Path) -> str:
    path = Path(filepath)
    if not path.exists():
        return ""
    with open(path, 'r', encoding='utf-8') as f:
        return f.read().strip()

class OpenClawConfig:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)
        self.config = load_json(self.root_dir / "config_templates" / "openclaw.json")
        self.auth = load_json(self.root_dir / "config_templates" / "auth-profiles.json") # We might need to copy config_templates
        
        # Load Soul prompt
        self.soul_prompt = read_markdown_file(self.root_dir / "soul.md")
        self.guardrails = read_markdown_file(self.root_dir / "guardrails.md")
        self.pipelines = read_markdown_file(self.root_dir / "pipelines" / "pipeline.md")

    def get_agent_config(self, agent_name: str) -> Dict[str, Any]:
        agent_dir = self.root_dir / "agents" / agent_name
        if not agent_dir.exists():
            raise ValueError(f"Agent {agent_name} not found.")
            
        manifest = load_json(agent_dir / "manifest.json")
        skill = parse_skill_md(agent_dir / "SKILL.md")
        
        return {
            "manifest": manifest,
            "skill": skill
        }
