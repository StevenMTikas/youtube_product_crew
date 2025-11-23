"""
Reorganized Gradio GUI for managing YouTube Product Crew URL database.

This module provides the main Gradio interface creation and launch functionality
with improved organization using collapsible accordions.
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
from .gui_cost_handlers import (
    check_budget_alert_interface,
    export_cost_data_interface,
    get_cost_statistics_interface,
    get_execution_cost_interface,
    get_monthly_costs_interface,
    get_recent_executions_interface,
)
from .gui_crew_handlers import (
    reset_form,
    run_crew_with_affiliate_link,
    run_crew_with_affiliate_link_async,
)
from .gui_export_handlers import (
    export_affiliate_links_csv_interface,
    export_affiliate_links_json_interface,
    export_output_files_interface,
    export_urls_csv_interface,
    export_urls_json_interface,
)
from .gui_metrics_handlers import (
    export_metrics_data_interface,
    get_execution_metrics_interface,
    get_fastest_executions_interface,
    get_monthly_metrics_interface,
    get_performance_summary_interface,
    get_product_metrics_interface,
    get_slowest_executions_interface,
    get_task_performance_interface,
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
    Create and return the Gradio interface for YouTube Product Crew management.
    
    Builds a complete Gradio web interface with collapsible sections for:
    - Product Crew execution (expanded by default)
    - Performance metrics tracking
    - API cost tracking
    - Content URL management
    - Affiliate link management
    - Data export
    
    Returns:
        Gradio Blocks interface object ready to be launched.
    """

    with gr.Blocks(title="YouTube Product Crew - URL Manager", theme=gr.themes.Soft()) as interface:
        gr.Markdown("# 🎬 YouTube Product Crew - URL Manager")
        gr.Markdown(
            "Manage URLs, social media profiles, and content for YouTube video descriptions."
        )
        
        # Section 1: YouTube Product Crew Management System (OPEN by default)
        with gr.Accordion("🎬 YouTube Product Crew Management System", open=True):
            gr.Markdown("*Run the YouTube Product Crew workflow to generate content for your products*")
            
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

            async_handler = (
                gr.async_handler(run_crew_with_affiliate_link_async)
                if hasattr(gr, "async_handler")
                else run_crew_with_affiliate_link_async
            )

            run_crew_btn.click(
                fn=async_handler,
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
        
        # Section 2: Performance Metrics (COLLAPSED by default)
        with gr.Accordion("⚡ Performance Metrics", open=False):
            gr.Markdown("*Monitor execution performance, timing, and success rates*")
            
            with gr.Tabs():
                # Execution Metrics Tab
                with gr.Tab("📊 Execution Metrics"):
                    gr.Markdown("##### View detailed metrics for a specific execution")
                    
                    with gr.Row():
                        with gr.Column():
                            metrics_execution_id_input = gr.Textbox(
                                label="Execution ID",
                                placeholder="Enter execution ID (e.g., exec_20241122_123456_abcd1234)",
                                info="Execution ID is shown in crew execution results",
                            )
                            get_execution_metrics_btn = gr.Button("Get Execution Metrics", variant="primary")
                            execution_metrics_output = gr.Textbox(
                                label="Execution Metrics",
                                lines=25,
                                interactive=False,
                                show_copy_button=True,
                            )
                    
                    get_execution_metrics_btn.click(
                        fn=get_execution_metrics_interface,
                        inputs=[metrics_execution_id_input],
                        outputs=execution_metrics_output,
                    )
                
                # Performance Summary Tab
                with gr.Tab("📈 Performance Summary"):
                    gr.Markdown("##### View overall performance statistics")
                    
                    with gr.Row():
                        with gr.Column():
                            get_performance_summary_btn = gr.Button("Get Performance Summary", variant="primary")
                            performance_summary_output = gr.Textbox(
                                label="Performance Summary",
                                lines=20,
                                interactive=False,
                                show_copy_button=True,
                            )
                    
                    get_performance_summary_btn.click(
                        fn=get_performance_summary_interface,
                        inputs=[],
                        outputs=performance_summary_output,
                    )
                
                # Product Metrics Tab
                with gr.Tab("📦 Product Metrics"):
                    gr.Markdown("##### View metrics for a specific product")
                    
                    with gr.Row():
                        with gr.Column():
                            product_metrics_name_input = gr.Textbox(
                                label="Product Name",
                                placeholder="Enter product name",
                            )
                            get_product_metrics_btn = gr.Button("Get Product Metrics", variant="primary")
                            product_metrics_output = gr.Textbox(
                                label="Product Metrics",
                                lines=20,
                                interactive=False,
                                show_copy_button=True,
                            )
                    
                    get_product_metrics_btn.click(
                        fn=get_product_metrics_interface,
                        inputs=[product_metrics_name_input],
                        outputs=product_metrics_output,
                    )
                
                # Task Performance Tab
                with gr.Tab("⚙️ Task Performance"):
                    gr.Markdown("##### View performance statistics for tasks")
                    
                    with gr.Row():
                        with gr.Column():
                            task_name_input = gr.Textbox(
                                label="Task Name (Optional)",
                                placeholder="Leave empty for all tasks",
                            )
                            get_task_performance_btn = gr.Button("Get Task Performance", variant="primary")
                            task_performance_output = gr.Textbox(
                                label="Task Performance",
                                lines=15,
                                interactive=False,
                                show_copy_button=True,
                            )
                    
                    get_task_performance_btn.click(
                        fn=get_task_performance_interface,
                        inputs=[task_name_input],
                        outputs=task_performance_output,
                    )
                
                # Slowest/Fastest Tab
                with gr.Tab("🏃 Speed Analysis"):
                    gr.Markdown("##### Compare fastest and slowest executions")
                    
                    with gr.Row():
                        with gr.Column():
                            gr.Markdown("**Slowest Executions**")
                            slowest_limit_input = gr.Slider(
                                label="Number of Executions",
                                minimum=5,
                                maximum=50,
                                value=10,
                                step=5,
                            )
                            get_slowest_executions_btn = gr.Button("Get Slowest Executions", variant="primary")
                            slowest_executions_output = gr.Textbox(
                                label="Slowest Executions",
                                lines=15,
                                interactive=False,
                                show_copy_button=True,
                            )
                        
                        with gr.Column():
                            gr.Markdown("**Fastest Executions**")
                            fastest_limit_input = gr.Slider(
                                label="Number of Executions",
                                minimum=5,
                                maximum=50,
                                value=10,
                                step=5,
                            )
                            get_fastest_executions_btn = gr.Button("Get Fastest Executions", variant="primary")
                            fastest_executions_output = gr.Textbox(
                                label="Fastest Executions",
                                lines=15,
                                interactive=False,
                                show_copy_button=True,
                            )
                    
                    get_slowest_executions_btn.click(
                        fn=lambda limit: get_slowest_executions_interface(int(limit)),
                        inputs=[slowest_limit_input],
                        outputs=slowest_executions_output,
                    )
                    
                    get_fastest_executions_btn.click(
                        fn=lambda limit: get_fastest_executions_interface(int(limit)),
                        inputs=[fastest_limit_input],
                        outputs=fastest_executions_output,
                    )
                
                # Monthly Metrics Tab
                with gr.Tab("📅 Monthly Metrics"):
                    gr.Markdown("##### View monthly performance metrics")
                    
                    with gr.Row():
                        with gr.Column():
                            metrics_year_input = gr.Number(
                                label="Year (optional)",
                                placeholder="Leave empty for current year",
                                precision=0,
                            )
                            metrics_month_input = gr.Number(
                                label="Month (optional)",
                                placeholder="Leave empty for current month",
                                precision=0,
                                minimum=1,
                                maximum=12,
                            )
                            get_monthly_metrics_btn = gr.Button("Get Monthly Metrics", variant="primary")
                            monthly_metrics_output = gr.Textbox(
                                label="Monthly Metrics",
                                lines=15,
                                interactive=False,
                                show_copy_button=True,
                            )
                    
                    get_monthly_metrics_btn.click(
                        fn=lambda y, m: get_monthly_metrics_interface(
                            int(y) if y and y > 0 else None,
                            int(m) if m and m > 0 else None
                        ),
                        inputs=[metrics_year_input, metrics_month_input],
                        outputs=monthly_metrics_output,
                    )
                
                # Export Metrics Tab
                with gr.Tab("📥 Export Metrics"):
                    gr.Markdown("##### Export metrics data to CSV or JSON")
                    
                    with gr.Row():
                        with gr.Column():
                            export_metrics_format = gr.Radio(
                                label="Export Format",
                                choices=["csv", "json"],
                                value="csv",
                            )
                            export_metrics_product_name = gr.Textbox(
                                label="Product Name (optional)",
                                placeholder="Leave empty to export all records",
                                info="Filter by specific product name",
                            )
                            export_metrics_btn = gr.Button("Export Metrics Data", variant="primary")
                            export_metrics_output = gr.Textbox(
                                label="Export Result",
                                lines=5,
                                interactive=False,
                                show_copy_button=True,
                            )
                    
                    export_metrics_btn.click(
                        fn=export_metrics_data_interface,
                        inputs=[export_metrics_format, export_metrics_product_name],
                        outputs=export_metrics_output,
                    )
        
        # Section 3: API Cost Tracking (COLLAPSED by default)
        with gr.Accordion("💰 API Cost Tracking", open=False):
            gr.Markdown("*Monitor API costs per execution, monthly totals, and budget alerts*")
            
            with gr.Tabs():
                # Execution Cost Tab
                with gr.Tab("📊 Execution Cost"):
                    gr.Markdown("##### View cost breakdown for a specific execution")
                    
                    with gr.Row():
                        with gr.Column():
                            execution_id_input = gr.Textbox(
                                label="Execution ID",
                                placeholder="Enter execution ID (e.g., exec_20241122_123456_abcd1234)",
                                info="Execution ID is shown in crew execution results",
                            )
                            get_execution_cost_btn = gr.Button("Get Cost Breakdown", variant="primary")
                            execution_cost_output = gr.Textbox(
                                label="Cost Breakdown",
                                lines=20,
                                interactive=False,
                                show_copy_button=True,
                            )
                    
                    get_execution_cost_btn.click(
                        fn=lambda x: get_execution_cost_interface(x),
                        inputs=[execution_id_input],
                        outputs=execution_cost_output,
                    )
                
                # Monthly Costs Tab
                with gr.Tab("📅 Monthly Costs"):
                    gr.Markdown("##### View monthly cost summary and statistics")
                    
                    with gr.Row():
                        with gr.Column():
                            cost_year_input = gr.Number(
                                label="Year (optional)",
                                placeholder="Leave empty for current year",
                                precision=0,
                            )
                            cost_month_input = gr.Number(
                                label="Month (optional)",
                                placeholder="Leave empty for current month",
                                precision=0,
                                minimum=1,
                                maximum=12,
                            )
                            get_monthly_cost_btn = gr.Button("Get Monthly Costs", variant="primary")
                            monthly_cost_output = gr.Textbox(
                                label="Monthly Cost Summary",
                                lines=10,
                                interactive=False,
                                show_copy_button=True,
                            )
                    
                    get_monthly_cost_btn.click(
                        fn=lambda y, m: get_monthly_costs_interface(
                            int(y) if y and y > 0 else None,
                            int(m) if m and m > 0 else None
                        ),
                        inputs=[cost_year_input, cost_month_input],
                        outputs=monthly_cost_output,
                    )
                
                # Recent Executions Tab
                with gr.Tab("📋 Recent Executions"):
                    gr.Markdown("##### View recent executions with cost information")
                    
                    with gr.Row():
                        with gr.Column():
                            recent_limit_input = gr.Slider(
                                label="Number of Executions",
                                minimum=5,
                                maximum=50,
                                value=10,
                                step=5,
                            )
                            get_recent_executions_btn = gr.Button("Get Recent Executions", variant="primary")
                            recent_executions_output = gr.Textbox(
                                label="Recent Executions",
                                lines=20,
                                interactive=False,
                                show_copy_button=True,
                            )
                    
                    get_recent_executions_btn.click(
                        fn=lambda limit: get_recent_executions_interface(int(limit)),
                        inputs=[recent_limit_input],
                        outputs=recent_executions_output,
                    )
                
                # Budget Alerts Tab
                with gr.Tab("🚨 Budget Alerts"):
                    gr.Markdown("##### Check budget status and alerts")
                    
                    with gr.Row():
                        with gr.Column():
                            budget_limit_input = gr.Number(
                                label="Budget Limit (USD)",
                                placeholder="Enter budget limit",
                                value=100.0,
                                minimum=0.01,
                            )
                            budget_period_input = gr.Radio(
                                label="Period",
                                choices=["daily", "monthly", "total"],
                                value="monthly",
                            )
                            check_budget_btn = gr.Button("Check Budget", variant="primary")
                            budget_alert_output = gr.Textbox(
                                label="Budget Status",
                                lines=8,
                                interactive=False,
                                show_copy_button=True,
                            )
                    
                    check_budget_btn.click(
                        fn=lambda limit, period: check_budget_alert_interface(limit, period)[0],
                        inputs=[budget_limit_input, budget_period_input],
                        outputs=budget_alert_output,
                    )
                
                # Statistics Tab
                with gr.Tab("📈 Statistics"):
                    gr.Markdown("##### Overall cost statistics")
                    
                    with gr.Row():
                        with gr.Column():
                            get_statistics_btn = gr.Button("Get Statistics", variant="primary")
                            statistics_output = gr.Textbox(
                                label="Cost Statistics",
                                lines=15,
                                interactive=False,
                                show_copy_button=True,
                            )
                    
                    get_statistics_btn.click(
                        fn=get_cost_statistics_interface,
                        inputs=[],
                        outputs=statistics_output,
                    )
                
                # Export Costs Tab
                with gr.Tab("📥 Export Cost Data"):
                    gr.Markdown("##### Export cost data to CSV or JSON")
                    
                    with gr.Row():
                        with gr.Column():
                            export_cost_format = gr.Radio(
                                label="Export Format",
                                choices=["csv", "json"],
                                value="csv",
                            )
                            export_cost_execution_id = gr.Textbox(
                                label="Execution ID (optional)",
                                placeholder="Leave empty to export all records",
                                info="Filter by specific execution ID",
                            )
                            export_cost_btn = gr.Button("Export Cost Data", variant="primary")
                            export_cost_output = gr.Textbox(
                                label="Export Result",
                                lines=5,
                                interactive=False,
                                show_copy_button=True,
                            )
                    
                    export_cost_btn.click(
                        fn=export_cost_data_interface,
                        inputs=[export_cost_format, export_cost_execution_id],
                        outputs=export_cost_output,
                    )
        
        # Section 4: Content URL Management (COLLAPSED by default)
        with gr.Accordion("📝 Content URL Management", open=False):
            gr.Markdown("*Add, view, update, and search content URLs*")
            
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
                        headers=[
                            "ID",
                            "URL",
                            "Title",
                            "Keywords",
                            "Content Type",
                            "Description",
                            "Status",
                        ],
                        datatype=["str", "str", "str", "str", "str", "str", "str"],
                        interactive=False,
                        wrap=True,
                    )

                    view_btn.click(
                        fn=lambda ct: get_urls_interface(ct if ct != "all" else None),
                        inputs=[view_content_type],
                        outputs=urls_table,
                    )

                    search_btn.click(
                        fn=search_urls_interface, inputs=[search_term], outputs=urls_table
                    )
                    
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
                            update_url = gr.Textbox(label="New URL", placeholder="New URL")
                            update_title = gr.Textbox(label="New Title", placeholder="New title")
                            update_keywords = gr.Textbox(
                                label="New Keywords", placeholder="New keywords (comma-separated)"
                            )
                            update_content_type = gr.Dropdown(
                                choices=CONTENT_TYPES, label="New Content Type"
                            )
                            update_description = gr.Textbox(
                                label="New Description", placeholder="New description", lines=3
                            )
                            update_btn = gr.Button("Update URL", variant="primary")
                            update_output = gr.Textbox(label="Result", interactive=False)

                    update_btn.click(
                        fn=update_url_interface,
                        inputs=[
                            update_id,
                            update_url,
                            update_title,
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

                    delete_btn.click(
                        fn=delete_url_interface, inputs=[delete_id], outputs=delete_output
                    )

                # Product URL Search Tab
                with gr.Tab("🔍 Product URL Search"):
                    gr.Markdown("##### Find relevant URLs for a product")

                    with gr.Row():
                        with gr.Column():
                            product_name_search = gr.Textbox(
                                label="Product Name",
                                placeholder="Enter product name to find relevant URLs",
                            )
                            product_search_btn = gr.Button("Find URLs", variant="primary")

                            product_urls_table = gr.Dataframe(
                                headers=["ID", "URL", "Title", "Keywords", "Type", "Description"],
                                datatype=["str", "str", "str", "str", "str", "str"],
                                interactive=False,
                                wrap=True,
                            )

                    product_search_btn.click(
                        fn=get_relevant_urls_for_product,
                        inputs=[product_name_search],
                        outputs=product_urls_table,
                    )
        
        # Section 5: Manage Existing Affiliate Links (COLLAPSED by default)
        with gr.Accordion("💰 Manage Existing Affiliate Links", open=False):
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
        
        # Section 6: Export Data (COLLAPSED by default)
        with gr.Accordion("📥 Export Data", open=False):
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

    return interface


def launch_gui(
    share: bool = False,
    server_name: Optional[str] = None,
    server_port: Optional[int] = None,
) -> None:
    """
    Launch the Gradio interface.
    
    This is the main entry point called by main.py.

    Args:
        share: Whether to create a public share link
        server_name: Server name/IP to bind to (defaults to DEFAULT_HOST)
        server_port: Port number to run the server on (defaults to DEFAULT_PORT)
    """
    # Use provided values or defaults
    if server_name is None:
        server_name = DEFAULT_HOST
    
    if server_port is None:
        server_port = int(os.getenv(ENV_PORT, DEFAULT_PORT))

    interface = create_gradio_interface()

    logger.info(f"Launching Gradio interface on {server_name}:{server_port}")

    try:
        interface.launch(
            server_name=server_name,
            server_port=server_port,
            share=share,
            show_error=True,
        )
    except PermissionError as exc:
        logger.error(f"Permission error launching Gradio interface: {exc}")
        raise
    except OSError as exc:
        if "Permission" in str(exc):
            logger.error(f"Permission denied launching Gradio interface: {exc}")
            raise PermissionError("Permission denied while launching Gradio interface") from exc
        logger.error(f"OS error launching Gradio interface: {exc}")
        raise
    except ValueError as exc:
        error_msg = f"Invalid server configuration: {exc}"
        logger.error(error_msg)
        raise ValueError(error_msg) from exc
    except Exception as exc:
        error_msg = f"Unexpected error launching GUI: {exc}"
        logger.error(error_msg)
        raise RuntimeError(error_msg) from exc


def launch(port: Optional[int] = None, server: bool = False, share: bool = False):
    """
    Legacy launch function for backward compatibility.

    Args:
        port: Port number to run the server on (defaults to env or DEFAULT_PORT)
        server: Whether to run on external server (0.0.0.0)
        share: Whether to create a public share link
    """
    # Get port from environment or use default
    if port is None:
        port = int(os.getenv(ENV_PORT, DEFAULT_PORT))
    
    server_name = "0.0.0.0" if server else DEFAULT_HOST
    
    launch_gui(share=share, server_name=server_name, server_port=port)


if __name__ == "__main__":
    launch()

