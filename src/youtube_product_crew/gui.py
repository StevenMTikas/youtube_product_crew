"""
Gradio GUI for managing YouTube Product Crew URL database.

This module provides the main Gradio interface creation and launch functionality.
Handler functions for URLs, affiliate links, and crew execution are organized
in separate modules for better code organization.
"""

# Standard library imports
import os
from typing import Optional

# Third-party imports
import gradio as gr

# Local application imports
from .constants import (
    CONTENT_TYPE_OTHER,
    CONTENT_TYPES,
    DEFAULT_HOST,
    DEFAULT_PORT,
    ENV_PORT,
)
from .gui_affiliate_handlers import (
    delete_affiliate_link_interface,
    get_affiliate_links_interface,
    search_affiliate_links_interface,
    update_affiliate_link_interface,
)
from .gui_crew_handlers import reset_form, run_crew_with_affiliate_link
from .gui_export_handlers import (
    export_affiliate_links_csv_interface,
    export_affiliate_links_json_interface,
    export_output_files_interface,
    export_urls_csv_interface,
    export_urls_json_interface,
)
from .gui_url_handlers import (
    add_url_interface,
    delete_url_interface,
    get_relevant_urls_for_product,
    get_urls_interface,
    search_urls_interface,
    update_url_interface,
)
from .logging_config import get_logger

logger = get_logger(__name__)


def create_gradio_interface():
    """
    Create and return the Gradio interface for URL and affiliate link management.
    
    Builds a complete Gradio web interface with tabs for:
    - Product Crew execution with affiliate links
    - Affiliate link management (view, update, delete)
    - Content URL management (add, view, update, delete, search)
    - Product-specific URL search
    
    Returns:
        Gradio Blocks interface object ready to be launched.
    """

    with gr.Blocks(title="YouTube Product Crew - URL Manager", theme=gr.themes.Soft()) as interface:
        gr.Markdown("# 🎬 YouTube Product Crew - URL Manager")
        gr.Markdown(
            "Manage URLs, social media profiles, and content for YouTube video descriptions."
        )

        # Export Section
        gr.Markdown("## 📥 Export Data")
        gr.Markdown("*Export URLs, affiliate links, and research output files*")
        
        with gr.Row():
            with gr.Column():
                export_product_name = gr.Textbox(
                    label="Product Name (Optional)",
                    placeholder="Leave empty to export all output files",
                    info="Filter output files by product name",
                )
                export_output_btn = gr.Button("📦 Export Output Files (ZIP)", variant="primary")
                export_output_result = gr.Textbox(label="Export Result", interactive=False)
        
        export_output_btn.click(
            fn=export_output_files_interface,
            inputs=[export_product_name],
            outputs=export_output_result,
        )
        
        gr.Markdown("---")

        # Main sections
        gr.Markdown("## 🎬 YouTube Product Crew Management System")

        # Section 1: Product Management & Affiliate Links
        gr.Markdown("### 🎬 Product Management & Affiliate Links")

        # Unified Product Crew and Affiliate Link Section
        gr.Markdown("#### 🚀 Run Product Crew with Affiliate Link")
        with gr.Row():
            with gr.Column():
                runner_product_name = gr.Textbox(
                    label="Product Name",
                    placeholder="Enter the product name to generate content for",
                    info="This will run the full YouTube Product Crew workflow",
                )
                runner_affiliate_url = gr.Textbox(
                    label="Affiliate URL",
                    placeholder="https://example.com/affiliate-link",
                    info="Affiliate link for this product",
                )
                runner_product_description = gr.Textbox(
                    label="Product Description",
                    placeholder="Brief description of the product",
                    lines=3,
                    info="Description of the product",
                )
                runner_category = gr.Textbox(
                    label="Category",
                    placeholder="e.g., Electronics, Home, Tech",
                    info="Product category",
                )
                with gr.Row():
                    run_crew_btn = gr.Button(
                        "🚀 Run Product Crew & Add Affiliate Link", variant="primary", size="lg"
                    )
                    reset_btn = gr.Button("🔄 Reset Form", variant="secondary", size="lg")

                run_crew_output = gr.Textbox(
                    label="Crew Execution Results",
                    lines=15,
                    interactive=False,
                    show_copy_button=True,
                )
                run_crew_progress = gr.Progress()

        run_crew_btn.click(
            fn=run_crew_with_affiliate_link,
            inputs=[
                runner_product_name,
                runner_affiliate_url,
                runner_product_description,
                runner_category,
            ],
            outputs=run_crew_output,
        )

        reset_btn.click(
            fn=reset_form,
            inputs=[],
            outputs=[
                runner_product_name,
                runner_affiliate_url,
                runner_product_description,
                runner_category,
                run_crew_output,
            ],
        )

        # Affiliate Links Management Section (for viewing and managing existing links)
        gr.Markdown("#### 💰 Manage Existing Affiliate Links")
        gr.Markdown("*View, update, and delete existing affiliate links*")

        with gr.Tabs():
            # View Affiliate Links Tab
            with gr.Tab("📋 View Affiliate Links"):
                gr.Markdown("##### View and manage affiliate links")

                with gr.Row():
                    with gr.Column():
                        view_aff_search = gr.Textbox(
                            label="Search", placeholder="Search affiliate links"
                        )
                        view_aff_btn = gr.Button("Refresh", variant="secondary")
                        search_aff_btn = gr.Button("Search", variant="secondary")
                
                with gr.Row():
                    export_aff_json_btn = gr.Button("📥 Export to JSON", variant="secondary")
                    export_aff_csv_btn = gr.Button("📥 Export to CSV", variant="secondary")
                
                export_aff_output = gr.Textbox(label="Export Result", interactive=False)

                affiliate_links_table = gr.Dataframe(
                    headers=[
                        "ID",
                        "Product Name",
                        "Affiliate URL",
                        "Category",
                        "Description",
                        "Status",
                    ],
                    datatype=["str", "str", "str", "str", "str", "str"],
                    interactive=False,
                    wrap=True,
                )

                view_aff_btn.click(
                    fn=get_affiliate_links_interface, inputs=[], outputs=affiliate_links_table
                )

                search_aff_btn.click(
                    fn=search_affiliate_links_interface,
                    inputs=[view_aff_search],
                    outputs=affiliate_links_table,
                )
                
                export_aff_json_btn.click(
                    fn=export_affiliate_links_json_interface,
                    inputs=[],
                    outputs=export_aff_output,
                )
                
                export_aff_csv_btn.click(
                    fn=export_affiliate_links_csv_interface,
                    inputs=[],
                    outputs=export_aff_output,
                )

            # Update Affiliate Link Tab
            with gr.Tab("✏️ Update Affiliate Link"):
                gr.Markdown("##### Update an existing affiliate link")

                with gr.Row():
                    with gr.Column():
                        update_aff_id = gr.Textbox(
                            label="Link ID",
                            placeholder="Enter the ID of the affiliate link to update",
                        )
                        update_aff_product_name = gr.Textbox(
                            label="Product Name", placeholder="Product name"
                        )
                        update_aff_url = gr.Textbox(
                            label="Affiliate URL", placeholder="New affiliate URL"
                        )
                        update_aff_description = gr.Textbox(
                            label="Product Description", placeholder="New description", lines=3
                        )
                        update_aff_category = gr.Textbox(
                            label="Category", placeholder="New category"
                        )
                        update_aff_btn = gr.Button("Update Affiliate Link", variant="primary")
                        update_aff_output = gr.Textbox(label="Result", interactive=False)

                update_aff_btn.click(
                    fn=update_affiliate_link_interface,
                    inputs=[
                        update_aff_id,
                        update_aff_product_name,
                        update_aff_url,
                        update_aff_description,
                        update_aff_category,
                    ],
                    outputs=update_aff_output,
                )

            # Delete Affiliate Link Tab
            with gr.Tab("🗑️ Delete Affiliate Link"):
                gr.Markdown("##### Delete an affiliate link")

                with gr.Row():
                    with gr.Column():
                        delete_aff_id = gr.Textbox(
                            label="Link ID",
                            placeholder="Enter the ID of the affiliate link to delete",
                        )
                        delete_aff_btn = gr.Button("Delete Affiliate Link", variant="stop")
                        delete_aff_output = gr.Textbox(label="Result", interactive=False)

                delete_aff_btn.click(
                    fn=delete_affiliate_link_interface,
                    inputs=[delete_aff_id],
                    outputs=delete_aff_output,
                )

        # Section 2: Content URL Management
        gr.Markdown("### 📝 Content URL Management")
        with gr.Tabs():
            # Add URL Tab
            with gr.Tab("➕ Add New URL"):
                gr.Markdown("##### Add a new URL to the database")

                with gr.Row():
                    with gr.Column():
                        add_url = gr.Textbox(
                            label="URL", placeholder="https://example.com", info="The URL to add"
                        )
                        add_title = gr.Textbox(
                            label="Title",
                            placeholder="Video/Content Title",
                            info="Title of the content",
                        )
                        add_keywords = gr.Textbox(
                            label="Keywords",
                            placeholder="keyword1, keyword2, keyword3",
                            info="Comma-separated keywords",
                        )
                        add_content_type = gr.Dropdown(
                            choices=CONTENT_TYPES,
                            value=CONTENT_TYPE_OTHER,
                            label="Content Type",
                            info="Type of content",
                        )
                        add_description = gr.Textbox(
                            label="Description", placeholder="Optional description", lines=3
                        )
                        add_btn = gr.Button("Add URL", variant="primary")
                        add_output = gr.Textbox(label="Result", interactive=False)

                add_btn.click(
                    fn=add_url_interface,
                    inputs=[add_url, add_title, add_keywords, add_content_type, add_description],
                    outputs=add_output,
                )

            # View URLs Tab
            with gr.Tab("📋 View URLs"):
                gr.Markdown("##### View and manage existing URLs")

                with gr.Row():
                    with gr.Column():
                        view_content_type = gr.Dropdown(
                            choices=["all"] + CONTENT_TYPES,
                            value="all",
                            label="Filter by Content Type",
                        )
                        view_btn = gr.Button("Refresh", variant="secondary")
                        search_term = gr.Textbox(
                            label="Search", placeholder="Search by title, keywords, or description"
                        )
                        search_btn = gr.Button("Search", variant="secondary")
                
                with gr.Row():
                    export_urls_json_btn = gr.Button("📥 Export to JSON", variant="secondary")
                    export_urls_csv_btn = gr.Button("📥 Export to CSV", variant="secondary")
                
                export_urls_output = gr.Textbox(label="Export Result", interactive=False)

                urls_table = gr.Dataframe(
                    headers=["ID", "Title", "URL", "Type", "Keywords", "Description", "Status"],
                    datatype=["str", "str", "str", "str", "str", "str", "str"],
                    interactive=False,
                    wrap=True,
                )

                view_btn.click(
                    fn=get_urls_interface, inputs=[view_content_type], outputs=urls_table
                )

                search_btn.click(fn=search_urls_interface, inputs=[search_term], outputs=urls_table)
                
                export_urls_json_btn.click(
                    fn=export_urls_json_interface,
                    inputs=[],
                    outputs=export_urls_output,
                )
                
                export_urls_csv_btn.click(
                    fn=export_urls_csv_interface,
                    inputs=[],
                    outputs=export_urls_output,
                )

            # Update URL Tab
            with gr.Tab("✏️ Update URL"):
                gr.Markdown("##### Update an existing URL")

                with gr.Row():
                    with gr.Column():
                        update_id = gr.Textbox(
                            label="URL ID", placeholder="Enter the ID of the URL to update"
                        )
                        update_title = gr.Textbox(label="Title", placeholder="New title")
                        update_url = gr.Textbox(label="URL", placeholder="New URL")
                        update_keywords = gr.Textbox(
                            label="Keywords", placeholder="New keywords (comma-separated)"
                        )
                        update_content_type = gr.Dropdown(
                            choices=CONTENT_TYPES,
                            value=CONTENT_TYPE_OTHER,
                            label="Content Type",
                        )
                        update_description = gr.Textbox(
                            label="Description", placeholder="New description", lines=3
                        )
                        update_btn = gr.Button("Update URL", variant="primary")
                        update_output = gr.Textbox(label="Result", interactive=False)

                update_btn.click(
                    fn=update_url_interface,
                    inputs=[
                        update_id,
                        update_title,
                        update_url,
                        update_keywords,
                        update_content_type,
                        update_description,
                    ],
                    outputs=update_output,
                )

            # Delete URL Tab
            with gr.Tab("🗑️ Delete URL"):
                gr.Markdown("##### Delete a URL from the database")

                with gr.Row():
                    with gr.Column():
                        delete_id = gr.Textbox(
                            label="URL ID", placeholder="Enter the ID of the URL to delete"
                        )
                        delete_btn = gr.Button("Delete URL", variant="stop")
                        delete_output = gr.Textbox(label="Result", interactive=False)

                delete_btn.click(fn=delete_url_interface, inputs=[delete_id], outputs=delete_output)

            # Product Search Tab
            with gr.Tab("🔍 Find URLs for Product"):
                gr.Markdown("##### Find relevant URLs for a specific product")

                with gr.Row():
                    with gr.Column():
                        product_name = gr.Textbox(
                            label="Product Name",
                            placeholder="Enter product name to find relevant URLs",
                        )
                        find_btn = gr.Button("Find Relevant URLs", variant="primary")
                        find_output = gr.Markdown()

                find_btn.click(
                    fn=get_relevant_urls_for_product, inputs=[product_name], outputs=find_output
                )

        # Load initial data
        interface.load(fn=get_urls_interface, inputs=[gr.State("all")], outputs=urls_table)

        # Load initial affiliate links data
        interface.load(fn=get_affiliate_links_interface, inputs=[], outputs=affiliate_links_table)

    return interface


def launch_gui(share: bool = False, server_name: str = DEFAULT_HOST, server_port: Optional[int] = None) -> None:
    """
    Launch the Gradio GUI for URL and affiliate link management.
    
    Creates and launches the Gradio web interface. The server configuration
    is determined by environment variables and function parameters. If PORT
    environment variable is set, binds to EXTERNAL_HOST for external access.
    Otherwise, uses DEFAULT_HOST for local development.
    
    Args:
        share: Whether to create a public Gradio share link. If True, creates
            a temporary public URL accessible from anywhere.
        server_name: Host to bind to. Use EXTERNAL_HOST ("0.0.0.0") for external
            access, or DEFAULT_HOST ("127.0.0.1") for local-only access.
        server_port: Port to bind to. If None, reads from PORT environment
            variable or defaults to DEFAULT_PORT (7860).
            
    Raises:
        OSError: When the specified port is already in use or binding fails.
        Exception: Any other error during interface creation or launch.
    """
    interface = create_gradio_interface()

    # Determine port: use provided port, or PORT env var, or default to DEFAULT_PORT
    if server_port is None:
        server_port = int(os.environ.get(ENV_PORT, DEFAULT_PORT))

    logger.info(f"🚀 Launching Gradio interface on {server_name}:{server_port}")

    try:
        interface.launch(share=share, server_name=server_name, server_port=server_port)
    except OSError as e:
        # Port binding errors (port already in use, permission denied, etc.)
        if "Address already in use" in str(e) or "address is already in use" in str(e).lower():
            error_msg = f"Port {server_port} is already in use. Please choose a different port or stop the process using that port."
            logger.error(f"Port binding error: {error_msg}")
            raise OSError(error_msg) from e
        elif "Permission denied" in str(e) or "permission denied" in str(e).lower():
            error_msg = f"Permission denied binding to port {server_port}. Try using a port above 1024 or run with appropriate permissions."
            logger.error(f"Permission error: {error_msg}")
            raise PermissionError(error_msg) from e
        else:
            error_msg = f"OS error launching GUI on {server_name}:{server_port}: {e}"
            logger.error(error_msg)
            raise OSError(error_msg) from e
    except ValueError as e:
        # Invalid server configuration
        error_msg = f"Invalid server configuration: {e}"
        logger.error(error_msg)
        raise ValueError(error_msg) from e
    except Exception as e:
        # Catch any other unexpected errors
        error_msg = f"Unexpected error launching GUI: {e}"
        logger.error(error_msg)
        raise RuntimeError(error_msg) from e


if __name__ == "__main__":
    launch_gui()
