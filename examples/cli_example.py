"""
CLI application example using config_genie.

Run with: python examples/cli_example.py
Or with env vars: APP_INPUT_FILE=data.txt APP_MAX_ITEMS=500 python examples/cli_example.py
"""

import sys
from config_genie import ConfigGenie


class CLIConfig(ConfigGenie):
    """CLI application configuration."""
    input_file: str = "input.txt"
    output_file: str = "output.txt"
    verbose: bool = False
    max_items: int = 100
    log_level: str = "INFO"
    
    def _validate_max_items(self, value):
        """Validate max_items is positive."""
        if value < 1:
            raise ValueError("max_items must be at least 1")
    
    def _validate_log_level(self, value):
        """Validate log level."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if value not in valid_levels:
            raise ValueError(f"Log level must be one of: {', '.join(valid_levels)}")


def main():
    """Main CLI function."""
    # Load configuration
    # In a real app, you might parse command-line args to get config file path
    config = CLIConfig(
        config_files=["config.yaml"] if len(sys.argv) > 1 else None,
        env_prefix="APP_",
        strict=False  # Don't warn on CLI-specific args
    )
    config.load()
    
    # Simulate processing
    print(f"📁 Input file: {config.input_file}")
    print(f"📁 Output file: {config.output_file}")
    print(f"📊 Max items: {config.max_items}")
    print(f"🔊 Verbose: {config.verbose}")
    print(f"📝 Log level: {config.log_level}")
    
    # Simulate processing
    print(f"\n✅ Processing {config.input_file} -> {config.output_file}")
    print(f"   Processing up to {config.max_items} items...")
    
    if config.verbose:
        print("   [VERBOSE] Detailed processing information...")
    
    print("✅ Done!")


if __name__ == "__main__":
    main()

