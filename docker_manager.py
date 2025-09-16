#!/usr/bin/env python3
import docker
import typer
from rich.console import Console
from rich.table import Table
from rich.status import Status

console = Console()
app = typer.Typer(
    help="A command-line tool to manage Docker containers, images, networks, and volumes.",
    name="docker_manager",
    no_args_is_help=True
)

def get_docker_client():
    """Returns a Docker client instance, handling connection errors."""
    try:
        return docker.from_env()
    except docker.errors.DockerException as e:
        console.print(f"[bold red]Error:[/bold red] Could not connect to the Docker daemon. Is Docker running?", style="bold")
        raise typer.Exit(1)

# ----- Containers Command Group -----
@app.command(name="containers", help="Manage Docker containers.")
def manage_containers(
    all: bool = typer.Option(False, "--all", "-a", help="Show all containers, including stopped ones."),
    stop: str = typer.Option(None, "--stop", "-s", help="Stop a container by ID or name."),
    remove: str = typer.Option(None, "--remove", "-r", help="Remove a container by ID or name."),
):
    """
    List, stop, or remove Docker containers.
    """
    client = get_docker_client()

    if stop:
        try:
            container = client.containers.get(stop)
            container.stop()
            console.print(f"[bold green]Success:[/bold green] Container '{stop}' stopped.")
        except docker.errors.NotFound:
            console.print(f"[bold red]Error:[/bold red] Container '{stop}' not found.", style="bold")
    elif remove:
        try:
            container = client.containers.get(remove)
            container.remove()
            console.print(f"[bold green]Success:[/bold green] Container '{remove}' removed.")
        except docker.errors.NotFound:
            console.print(f"[bold red]Error:[/bold red] Container '{remove}' not found.", style="bold")
    else:
        # List containers
        containers = client.containers.list(all=all)
        if not containers:
            console.print("No containers found.", style="italic")
            return

        table = Table(title="[bold]Docker Containers[/bold]", show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("Name", style="green")
        table.add_column("Image", style="yellow")
        table.add_column("Status", style="blue")
        table.add_column("Ports", style="white")

        for container in containers:
            ports = ", ".join([f"{p.get('PrivatePort')}/{p.get('Type')}" for p in container.ports.get('80/tcp', [])])
            table.add_row(
                container.short_id,
                container.name,
                container.image.tags[0] if container.image.tags else container.image.short_id,
                container.status,
                ports
            )
        console.print(table)

# ----- Images Command Group -----
@app.command(name="images", help="Manage Docker images.")
def manage_images(
    remove: str = typer.Option(None, "--remove", "-r", help="Remove a single image by name or ID."),
    remove_all: bool = typer.Option(False, "--remove-all", "-a", help="Remove all images, including untagged ones."),
    yes: bool = typer.Option(False, "--yes", "-y", help="Skip the confirmation prompt."),
):
    """
    List or remove Docker images.
    """
    client = get_docker_client()

    if remove:
        try:
            client.images.remove(remove)
            console.print(f"[bold green]Success:[/bold green] Image '{remove}' removed.")
        except docker.errors.ImageNotFound:
            console.print(f"[bold red]Error:[/bold red] Image '{remove}' not found.", style="bold")
        except docker.errors.APIError as e:
            console.print(f"[bold red]Error:[/bold red] {e}", style="bold")
    elif remove_all:
        if not yes and not typer.confirm("[bold yellow]⚠️ WARNING:[/bold yellow] This will remove ALL images. Are you sure you want to proceed?"):
            raise typer.Exit()
        
        with console.status("[bold green]Removing all images...[/bold green]", spinner="dots"):
            try:
                images = client.images.list()
                if not images:
                    console.log("[bold yellow]No images found to remove.[/bold yellow]")
                    return

                for image in images:
                    try:
                        client.images.remove(image.id, force=True)
                        console.log(f"Image [bold green]'{image.tags[0] if image.tags else image.short_id}'[/bold green] removed.")
                    except docker.errors.APIError as e:
                        console.print(f"[bold red]Error:[/bold red] Failed to remove image '{image.tags[0] if image.tags else image.short_id}'. Reason: {e}")
                
                console.print("[bold green]✅ All images have been removed.[/bold green]")

            except Exception as e:
                console.print(f"[bold red]An unexpected error occurred:[/bold red] {e}")
    else:
        # List images
        images = client.images.list()
        if not images:
            console.print("No images found.", style="italic")
            return
        
        table = Table(title="[bold]Docker Images[/bold]", show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("Tag", style="green")
        table.add_column("Size", style="yellow")

        for image in images:
            size_mb = f"{image.attrs['Size'] / (1024*1024):.2f} MB"
            table.add_row(
                image.short_id.replace("sha256:", ""),
                image.tags[0] if image.tags else "<none>",
                size_mb,
            )
        console.print(table)


# ----- Networks Command Group -----
@app.command(name="networks", help="Manage Docker networks.")
def manage_networks(
    remove: str = typer.Option(None, "--remove", "-r", help="Remove a network by ID or name.")
):
    """
    List or remove Docker networks.
    """
    client = get_docker_client()

    if remove:
        try:
            network = client.networks.get(remove)
            network.remove()
            console.print(f"[bold green]Success:[/bold green] Network '{remove}' removed.")
        except docker.errors.NotFound:
            console.print(f"[bold red]Error:[/bold red] Network '{remove}' not found.", style="bold")
        except docker.errors.APIError as e:
            console.print(f"[bold red]Error:[/bold red] {e}", style="bold")
    else:
        networks = client.networks.list()
        if not networks:
            console.print("No networks found.", style="italic")
            return

        table = Table(title="[bold]Docker Networks[/bold]", show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan")
        table.add_column("Name", style="green")
        table.add_column("Type", style="yellow")
        table.add_column("Driver", style="blue")
        table.add_column("Scope", style="white")

        default_networks = ["bridge", "host", "none"]

        for network in networks:
            network_type = "[green]User-created[/green]" if network.name not in default_networks else "[magenta]Default[/magenta]"
            table.add_row(
                network.short_id,
                network.name,
                network_type,
                network.attrs['Driver'],
                network.attrs['Scope'],
            )
        console.print(table)

# ----- Volumes Command Group -----
@app.command(name="volumes", help="Manage Docker volumes.")
def manage_volumes(
    remove: str = typer.Option(None, "--remove", "-r", help="Remove a volume by name.")
):
    """
    List or remove Docker volumes.
    """
    client = get_docker_client()

    if remove:
        try:
            volume = client.volumes.get(remove)
            volume.remove()
            console.print(f"[bold green]Success:[/bold green] Volume '{remove}' removed.")
        except docker.errors.NotFound:
            console.print(f"[bold red]Error:[/bold red] Volume '{remove}' not found.", style="bold")
        except docker.errors.APIError as e:
            console.print(f"[bold red]Error:[/bold red] {e}", style="bold")
    else:
        volumes = client.volumes.list()
        if not volumes:
            console.print("No volumes found.", style="italic")
            return

        table = Table(title="[bold]Docker Volumes[/bold]", show_header=True, header_style="bold magenta")
        table.add_column("Name", style="cyan")
        table.add_column("Driver", style="green")
        table.add_column("Mountpoint", style="yellow")

        for volume in volumes:
            table.add_row(
                volume.name,
                volume.attrs['Driver'],
                volume.attrs['Mountpoint'],
            )
        console.print(table)


# ----- Purge Command -----
@app.command(name="purge", help="Stops all containers and removes all containers, networks, and volumes.")
def purge_resources(
    yes: bool = typer.Option(False, "--yes", "-y", help="Skip the confirmation prompt."),
):
    """
    Stops and removes all containers, user-defined networks, and volumes.
    """
    client = get_docker_client()
    
    if not yes and not typer.confirm("[bold yellow]⚠️ WARNING:[/bold yellow] This will stop and remove all containers, networks, and volumes. All data will be lost. Are you sure you want to proceed?"):
        raise typer.Exit()
    
    # Clean up containers
    with console.status("[bold green]Stopping and removing all containers...[/bold green]", spinner="dots"):
        containers = client.containers.list(all=True)
        if containers:
            for container in containers:
                try:
                    container.stop()
                    container.remove()
                    console.log(f"Container [bold green]'{container.name}'[/bold green] removed.")
                except docker.errors.APIError as e:
                    console.print(f"[bold red]Error:[/bold red] Failed to remove container '{container.name}'. Reason: {e}")
        else:
            console.log("No containers to remove.")

    # Clean up networks
    with console.status("[bold green]Removing user-defined networks...[/bold green]", spinner="dots"):
        default_networks = ["bridge", "host", "none"]
        networks = client.networks.list()
        networks_to_remove = [net for net in networks if net.name not in default_networks]
        if networks_to_remove:
            for network in networks_to_remove:
                try:
                    network.remove()
                    console.log(f"Network [bold green]'{network.name}'[/bold green] removed.")
                except docker.errors.APIError as e:
                    console.print(f"[bold red]Error:[/bold red] Failed to remove network '{network.name}'. Reason: {e}")
        else:
            console.log("No user-defined networks to remove.")
            
    # Clean up volumes
    with console.status("[bold green]Removing user-defined volumes...[/bold green]", spinner="dots"):
        volumes = client.volumes.list()
        if volumes:
            for volume in volumes:
                try:
                    volume.remove()
                    console.log(f"Volume [bold green]'{volume.name}'[/bold green] removed.")
                except docker.errors.APIError as e:
                    console.print(f"[bold red]Error:[/bold red] Failed to remove volume '{volume.name}'. Reason: {e}")
        else:
            console.log("No volumes to remove.")
            
    console.print("[bold green]✅ Docker resources purged. All containers, networks, and volumes have been removed.[/bold green]")


if __name__ == "__main__":
    app()
