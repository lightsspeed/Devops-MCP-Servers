"""CLI entry point for running MCP servers."""

import sys
import argparse
import asyncio
from multiprocessing import Process


def run_terraform_server():
    """Run the Terraform MCP server."""
    from ..terraform_server.main import main
    asyncio.run(main())


def run_aws_cost_server():
    """Run the AWS Cost MCP server."""
    from ..aws_cost_server.main import main
    asyncio.run(main())


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="AWS Terraform MCP Server - Cost estimation and tracking"
    )
    
    parser.add_argument(
        "--server",
        choices=["terraform", "aws-cost", "both"],
        default="both",
        help="Which server to run (default: both)"
    )
    
    args = parser.parse_args()
    
    if args.server == "terraform":
        print("Starting Terraform MCP server...", file=sys.stderr)
        run_terraform_server()
    
    elif args.server == "aws-cost":
        print("Starting AWS Cost MCP server...", file=sys.stderr)
        run_aws_cost_server()
    
    elif args.server == "both":
        print("Starting both MCP servers...", file=sys.stderr)
        print("Note: Running both servers requires separate MCP client configurations.", file=sys.stderr)
        print("Consider running them separately with --server=terraform or --server=aws-cost", file=sys.stderr)
        
        # Run both servers in separate processes
        terraform_process = Process(target=run_terraform_server, name="terraform-mcp")
        aws_cost_process = Process(target=run_aws_cost_server, name="aws-cost-mcp")
        
        try:
            terraform_process.start()
            aws_cost_process.start()
            
            terraform_process.join()
            aws_cost_process.join()
        
        except KeyboardInterrupt:
            print("\nShutting down servers...", file=sys.stderr)
            terraform_process.terminate()
            aws_cost_process.terminate()
            terraform_process.join()
            aws_cost_process.join()


if __name__ == "__main__":
    main()
