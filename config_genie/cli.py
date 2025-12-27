"""CLI tool for config_genie."""

import argparse
import json
import sys
from typing import Optional


def validate_config(
    config_class: type,
    config_files: Optional[list] = None,
    env_prefix: Optional[str] = None,
    output_format: str = "json"
) -> int:
    """
    Validate configuration and print resolved values.
    
    Args:
        config_class: The ConfigGenie subclass to validate
        config_files: List of config file paths
        env_prefix: Environment variable prefix
        output_format: Output format ('json', 'yaml', 'pretty')
        
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    try:
        # Create config instance
        config = config_class(
            config_files=config_files,
            env_prefix=env_prefix,
            strict=True
        )
        
        # Load configuration
        config.load()
        
        # Print resolved configuration
        config_dict = config.to_dict()
        
        if output_format == "json":
            print(json.dumps(config_dict, indent=2))
        elif output_format == "yaml":
            try:
                import yaml
                print(yaml.dump(config_dict, default_flow_style=False))
            except ImportError:
                print("PyYAML is required for YAML output. Using JSON instead.")
                print(json.dumps(config_dict, indent=2))
        elif output_format == "pretty":
            print("\nResolved Configuration:")
            print("=" * 50)
            for key, value in sorted(config_dict.items()):
                print(f"  {key}: {value!r}")
            print("=" * 50)
        else:
            print(f"Unknown output format: {output_format}")
            return 1
        
        print("\n✓ Configuration is valid", file=sys.stderr)
        return 0
        
    except Exception as e:
        print(f"✗ Configuration validation failed: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Validate and display configuration for config_genie"
    )
    
    parser.add_argument(
        "config_class",
        help="Python path to ConfigGenie subclass (e.g., 'myapp.config:AppConfig')"
    )
    
    parser.add_argument(
        "--files", "-f",
        nargs="+",
        help="Configuration files to load (YAML or JSON)"
    )
    
    parser.add_argument(
        "--env-prefix", "-e",
        help="Environment variable prefix (default: auto-detect from class name)"
    )
    
    parser.add_argument(
        "--format", "-o",
        choices=["json", "yaml", "pretty"],
        default="pretty",
        help="Output format (default: pretty)"
    )
    
    args = parser.parse_args()
    
    # Import the config class
    try:
        module_path, class_name = args.config_class.rsplit(":", 1)
        module = __import__(module_path, fromlist=[class_name])
        config_class = getattr(module, class_name)
    except (ValueError, ImportError, AttributeError) as e:
        print(f"Error importing config class: {e}", file=sys.stderr)
        print(
            "Expected format: 'module.path:ClassName' "
            "(e.g., 'myapp.config:AppConfig')",
            file=sys.stderr
        )
        return 1
    
    # Validate configuration
    exit_code = validate_config(
        config_class=config_class,
        config_files=args.files,
        env_prefix=args.env_prefix,
        output_format=args.format
    )
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()

