"""
Gradio GUI for managing YouTube Product Crew URL database.
"""
import gradio as gr
from typing import List
from .database import db_manager
from .affiliate_database import affiliate_db_manager
from .gui_helpers import (
    generic_add_interface,
    generic_get_interface,
    generic_search_interface,
    generic_update_interface,
    generic_delete_interface
)
from .utils import format_error, format_success, format_warning
import subprocess
import sys
import os

def add_url_interface(url: str, title: str, keywords: str, content_type: str, description: str) -> str:
    """Add a new URL to the database."""
    return generic_add_interface(
        db_manager,
        'add_url',
        {'url': 'url', 'title': 'title', 'keywords': 'keywords',
         'content_type': 'content_type', 'description': 'description'},
        ['url', 'title'],
        url=url, title=title, keywords=keywords,
        content_type=content_type, description=description
    )

def get_urls_interface(content_type: str = "all") -> List[List[str]]:
    """Get URLs from the database for display."""
    content_type_filter = None if content_type == "all" else content_type
    return generic_get_interface(
        db_manager,
        'get_urls',
        ['id', 'title', 'url', 'content_type', 'keywords', 'description', 'is_active'],
        content_type=content_type_filter
    )

def search_urls_interface(search_term: str) -> List[List[str]]:
    """Search URLs in the database."""
    return generic_search_interface(
        db_manager,
        'search_urls',
        ['id', 'title', 'url', 'content_type', 'keywords', 'description', 'is_active'],
        search_term,
        fallback_get_method='get_urls'
    )

def update_url_interface(url_id: str, title: str, url: str, keywords: str, content_type: str, description: str) -> str:
    """Update an existing URL."""
    return generic_update_interface(
        db_manager,
        'update_url',
        url_id,
        {'title': 'title', 'url': 'url', 'keywords': 'keywords',
         'content_type': 'content_type', 'description': 'description'},
        title=title, url=url, keywords=keywords,
        content_type=content_type, description=description
    )

def delete_url_interface(url_id: str) -> str:
    """Delete a URL from the database."""
    return generic_delete_interface(db_manager, 'delete_url', url_id)

def get_relevant_urls_for_product(product_name: str) -> str:
    """Get relevant URLs for a specific product."""
    try:
        if not product_name.strip():
            return "❌ Error: Product name is required."
        
        urls = db_manager.get_relevant_urls_for_product(product_name.strip())
        
        if not urls:
            return f"❌ No relevant URLs found for product: {product_name}"
        
        result = f"🔍 Found {len(urls)} relevant URLs for '{product_name}':\n\n"
        for i, url in enumerate(urls, 1):
            result += f"{i}. **{url.title}**\n"
            result += f"   URL: {url.url}\n"
            result += f"   Type: {url.content_type}\n"
            if url.keywords:
                result += f"   Keywords: {url.keywords}\n"
            if url.description:
                result += f"   Description: {url.description}\n"
            result += "\n"
        
        return result
    except Exception as e:
        return f"❌ Error finding relevant URLs: {str(e)}"

# Affiliate Link Management Functions
def add_affiliate_link_interface(product_name: str, affiliate_url: str, product_description: str, category: str) -> str:
    """Add a new affiliate link to the database."""
    return generic_add_interface(
        affiliate_db_manager,
        'add_affiliate_link',
        {'product_name': 'product_name', 'affiliate_url': 'affiliate_url',
         'product_description': 'product_description', 'category': 'category'},
        ['product_name', 'affiliate_url'],
        product_name=product_name, affiliate_url=affiliate_url,
        product_description=product_description, category=category
    )


def get_affiliate_links_interface() -> List[List[str]]:
    """Get affiliate links from the database for display."""
    return generic_get_interface(
        affiliate_db_manager,
        'get_affiliate_links',
        ['id', 'product_name', 'affiliate_url', 'category', 'product_description', 'is_active']
    )

def search_affiliate_links_interface(search_term: str) -> List[List[str]]:
    """Search affiliate links in the database."""
    return generic_search_interface(
        affiliate_db_manager,
        'search_affiliate_links',
        ['id', 'product_name', 'affiliate_url', 'category', 'product_description', 'is_active'],
        search_term,
        fallback_get_method='get_affiliate_links'
    )

def update_affiliate_link_interface(link_id: str, product_name: str, affiliate_url: str, product_description: str, category: str) -> str:
    """Update an existing affiliate link."""
    return generic_update_interface(
        affiliate_db_manager,
        'update_affiliate_link',
        link_id,
        {'product_name': 'product_name', 'affiliate_url': 'affiliate_url',
         'product_description': 'product_description', 'category': 'category'},
        product_name=product_name, affiliate_url=affiliate_url,
        product_description=product_description, category=category
    )

def delete_affiliate_link_interface(link_id: str) -> str:
    """Delete an affiliate link from the database."""
    return generic_delete_interface(affiliate_db_manager, 'delete_affiliate_link', link_id)

def reset_form() -> tuple:
    """Reset all form fields to empty values."""
    return "", "", "", "", ""

def run_crew_with_affiliate_link(product_name: str, affiliate_url: str, product_description: str, category: str) -> str:
    """Run the YouTube Product Crew with a specific product and add affiliate link."""
    try:
        if not product_name.strip():
            return format_error("Product name is required")

        if not affiliate_url.strip():
            return format_error("Affiliate URL is required")

        result_messages = []

        # Step 1: Add affiliate link to database
        try:
            affiliate_link = affiliate_db_manager.add_affiliate_link(
                product_name=product_name.strip(),
                affiliate_url=affiliate_url.strip(),
                product_description=product_description.strip() if product_description else None,
                category=category.strip() if category else None
            )
            result_messages.append(format_success(f"Added affiliate link: {affiliate_link.product_name} (ID: {affiliate_link.id})"))
        except Exception as e:
            result_messages.append(format_warning(f"Could not add affiliate link: {str(e)}"))

        # Step 2: Run the Product Crew using the crew_runner module
        try:
            from .crew_runner import run_crew_for_product

            # Run in subprocess for better isolation
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            env['PYTHONUTF8'] = '1'

            # Use the crew_runner module
            result = subprocess.run(
                [sys.executable, '-m', 'youtube_product_crew.crew_runner', product_name.strip()],
                capture_output=True,
                text=True,
                env=env,
                encoding='utf-8',
                errors='replace'
            )

            if result.returncode == 0:
                result_messages.append(format_success(f"Ran Product Crew for: {product_name.strip()}"))
                result_messages.append("📁 Output files generated in 'output/' folder:")
                result_messages.append("   • final_report.md - Comprehensive research report")
                result_messages.append("   • script.md - YouTube video script")
                result_messages.append("   • keywords.md - SEO keywords and tags")
                result_messages.append("   • title.md - Video title options")
                result_messages.append("   • description.md - Video description")
                result_messages.append("   • image_prompts.md - AI image generation prompts")
                result_messages.append("\n🎬 Your YouTube content is ready!")
            else:
                result_messages.append(format_error(f"Running Product Crew:\n{result.stderr}"))

        except Exception as e:
            result_messages.append(format_error(f"Running Product Crew: {str(e)}"))

        return "\n".join(result_messages)

    except Exception as e:
        return format_error(str(e))


def create_gradio_interface():
    """Create and return the Gradio interface."""
    
    with gr.Blocks(title="YouTube Product Crew - URL Manager", theme=gr.themes.Soft()) as interface:
        gr.Markdown("# 🎬 YouTube Product Crew - URL Manager")
        gr.Markdown("Manage URLs, social media profiles, and content for YouTube video descriptions.")
        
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
                    info="This will run the full YouTube Product Crew workflow"
                )
                runner_affiliate_url = gr.Textbox(
                    label="Affiliate URL", 
                    placeholder="https://example.com/affiliate-link",
                    info="Affiliate link for this product"
                )
                runner_product_description = gr.Textbox(
                    label="Product Description", 
                    placeholder="Brief description of the product",
                    lines=3,
                    info="Description of the product"
                )
                runner_category = gr.Textbox(
                    label="Category", 
                    placeholder="e.g., Electronics, Home, Tech",
                    info="Product category"
                )
                with gr.Row():
                    run_crew_btn = gr.Button("🚀 Run Product Crew & Add Affiliate Link", variant="primary", size="lg")
                    reset_btn = gr.Button("🔄 Reset Form", variant="secondary", size="lg")
                
                run_crew_output = gr.Textbox(
                    label="Crew Execution Results", 
                    lines=15, 
                    interactive=False,
                    show_copy_button=True
                )
        
        run_crew_btn.click(
            fn=run_crew_with_affiliate_link,
            inputs=[runner_product_name, runner_affiliate_url, runner_product_description, runner_category],
            outputs=run_crew_output
        )
        
        reset_btn.click(
            fn=reset_form,
            inputs=[],
            outputs=[runner_product_name, runner_affiliate_url, runner_product_description, runner_category, run_crew_output]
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
                        view_aff_search = gr.Textbox(label="Search", placeholder="Search affiliate links")
                        view_aff_btn = gr.Button("Refresh", variant="secondary")
                        search_aff_btn = gr.Button("Search", variant="secondary")
                
                affiliate_links_table = gr.Dataframe(
                    headers=["ID", "Product Name", "Affiliate URL", "Category", "Description", "Status"],
                    datatype=["str", "str", "str", "str", "str", "str"],
                    interactive=False,
                    wrap=True
                )
                
                view_aff_btn.click(
                    fn=get_affiliate_links_interface,
                    inputs=[],
                    outputs=affiliate_links_table
                )
                
                search_aff_btn.click(
                    fn=search_affiliate_links_interface,
                    inputs=[view_aff_search],
                    outputs=affiliate_links_table
                )
            
            # Update Affiliate Link Tab
            with gr.Tab("✏️ Update Affiliate Link"):
                gr.Markdown("##### Update an existing affiliate link")
                
                with gr.Row():
                    with gr.Column():
                        update_aff_id = gr.Textbox(label="Link ID", placeholder="Enter the ID of the affiliate link to update")
                        update_aff_product_name = gr.Textbox(label="Product Name", placeholder="Product name")
                        update_aff_url = gr.Textbox(label="Affiliate URL", placeholder="New affiliate URL")
                        update_aff_description = gr.Textbox(label="Product Description", placeholder="New description", lines=3)
                        update_aff_category = gr.Textbox(label="Category", placeholder="New category")
                        update_aff_btn = gr.Button("Update Affiliate Link", variant="primary")
                        update_aff_output = gr.Textbox(label="Result", interactive=False)
                
                update_aff_btn.click(
                    fn=update_affiliate_link_interface,
                    inputs=[update_aff_id, update_aff_product_name, update_aff_url, update_aff_description, update_aff_category],
                    outputs=update_aff_output
                )
            
            # Delete Affiliate Link Tab
            with gr.Tab("🗑️ Delete Affiliate Link"):
                gr.Markdown("##### Delete an affiliate link")
                
                with gr.Row():
                    with gr.Column():
                        delete_aff_id = gr.Textbox(label="Link ID", placeholder="Enter the ID of the affiliate link to delete")
                        delete_aff_btn = gr.Button("Delete Affiliate Link", variant="stop")
                        delete_aff_output = gr.Textbox(label="Result", interactive=False)
                
                delete_aff_btn.click(
                    fn=delete_affiliate_link_interface,
                    inputs=[delete_aff_id],
                    outputs=delete_aff_output
                )
        
        # Section 2: Content URL Management
        gr.Markdown("### 📝 Content URL Management")
        with gr.Tabs():
            # Add URL Tab
            with gr.Tab("➕ Add New URL"):
                gr.Markdown("##### Add a new URL to the database")
                
                with gr.Row():
                    with gr.Column():
                        add_url = gr.Textbox(label="URL", placeholder="https://example.com", info="The URL to add")
                        add_title = gr.Textbox(label="Title", placeholder="Video/Content Title", info="Title of the content")
                        add_keywords = gr.Textbox(label="Keywords", placeholder="keyword1, keyword2, keyword3", info="Comma-separated keywords")
                        add_content_type = gr.Dropdown(
                            choices=["youtube", "social", "other"],
                            value="other",
                            label="Content Type",
                            info="Type of content"
                        )
                        add_description = gr.Textbox(label="Description", placeholder="Optional description", lines=3)
                        add_btn = gr.Button("Add URL", variant="primary")
                        add_output = gr.Textbox(label="Result", interactive=False)
                
                add_btn.click(
                    fn=add_url_interface,
                    inputs=[add_url, add_title, add_keywords, add_content_type, add_description],
                    outputs=add_output
                )
            
            # View URLs Tab
            with gr.Tab("📋 View URLs"):
                gr.Markdown("##### View and manage existing URLs")
                
                with gr.Row():
                    with gr.Column():
                        view_content_type = gr.Dropdown(
                            choices=["all", "youtube", "social", "other"],
                            value="all",
                            label="Filter by Content Type"
                        )
                        view_btn = gr.Button("Refresh", variant="secondary")
                        search_term = gr.Textbox(label="Search", placeholder="Search by title, keywords, or description")
                        search_btn = gr.Button("Search", variant="secondary")
                
                urls_table = gr.Dataframe(
                    headers=["ID", "Title", "URL", "Type", "Keywords", "Description", "Status"],
                    datatype=["str", "str", "str", "str", "str", "str", "str"],
                    interactive=False,
                    wrap=True
                )
                
                view_btn.click(
                    fn=get_urls_interface,
                    inputs=[view_content_type],
                    outputs=urls_table
                )
                
                search_btn.click(
                    fn=search_urls_interface,
                    inputs=[search_term],
                    outputs=urls_table
                )
            
            # Update URL Tab
            with gr.Tab("✏️ Update URL"):
                gr.Markdown("##### Update an existing URL")
                
                with gr.Row():
                    with gr.Column():
                        update_id = gr.Textbox(label="URL ID", placeholder="Enter the ID of the URL to update")
                        update_title = gr.Textbox(label="Title", placeholder="New title")
                        update_url = gr.Textbox(label="URL", placeholder="New URL")
                        update_keywords = gr.Textbox(label="Keywords", placeholder="New keywords (comma-separated)")
                        update_content_type = gr.Dropdown(
                            choices=["youtube", "social", "other"],
                            value="other",
                            label="Content Type"
                        )
                        update_description = gr.Textbox(label="Description", placeholder="New description", lines=3)
                        update_btn = gr.Button("Update URL", variant="primary")
                        update_output = gr.Textbox(label="Result", interactive=False)
                
                update_btn.click(
                    fn=update_url_interface,
                    inputs=[update_id, update_title, update_url, update_keywords, update_content_type, update_description],
                    outputs=update_output
                )
            
            # Delete URL Tab
            with gr.Tab("🗑️ Delete URL"):
                gr.Markdown("##### Delete a URL from the database")
                
                with gr.Row():
                    with gr.Column():
                        delete_id = gr.Textbox(label="URL ID", placeholder="Enter the ID of the URL to delete")
                        delete_btn = gr.Button("Delete URL", variant="stop")
                        delete_output = gr.Textbox(label="Result", interactive=False)
                
                delete_btn.click(
                    fn=delete_url_interface,
                    inputs=[delete_id],
                    outputs=delete_output
                )
            
            # Product Search Tab
            with gr.Tab("🔍 Find URLs for Product"):
                gr.Markdown("##### Find relevant URLs for a specific product")
                
                with gr.Row():
                    with gr.Column():
                        product_name = gr.Textbox(label="Product Name", placeholder="Enter product name to find relevant URLs")
                        find_btn = gr.Button("Find Relevant URLs", variant="primary")
                        find_output = gr.Markdown()
                
                find_btn.click(
                    fn=get_relevant_urls_for_product,
                    inputs=[product_name],
                    outputs=find_output
                )
        
        # Load initial data
        interface.load(
            fn=get_urls_interface,
            inputs=[gr.State("all")],
            outputs=urls_table
        )
        
        # Load initial affiliate links data
        interface.load(
            fn=get_affiliate_links_interface,
            inputs=[],
            outputs=affiliate_links_table
        )
    
    return interface

def find_available_port(start_port: int = 7860, max_attempts: int = 10) -> int:
    """Find an available port starting from the given port."""
    import socket
    
    for port in range(start_port, start_port + max_attempts):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('127.0.0.1', port))
                return port
        except OSError:
            continue
    
    raise RuntimeError(f"Could not find an available port after {max_attempts} attempts starting from {start_port}")

def launch_gui(share: bool = False, server_name: str = "127.0.0.1", server_port: int = None):
    """Launch the Gradio GUI with automatic port finding."""
    interface = create_gradio_interface()
    
    # If no port specified, find an available one
    if server_port is None:
        try:
            server_port = find_available_port()
            print(f"🔍 Found available port: {server_port}")
        except RuntimeError as e:
            print(f"❌ {e}")
            sys.exit(1)
    
    try:
        interface.launch(share=share, server_name=server_name, server_port=server_port)
    except Exception as e:
        if "Address already in use" in str(e) or "port" in str(e).lower():
            print(f"⚠️  Port {server_port} is busy, trying to find another...")
            try:
                server_port = find_available_port(server_port + 1)
                print(f"🔍 Found alternative port: {server_port}")
                interface.launch(share=share, server_name=server_name, server_port=server_port)
            except RuntimeError as retry_error:
                print(f"❌ {retry_error}")
                sys.exit(1)
        else:
            raise e

if __name__ == "__main__":
    launch_gui()
