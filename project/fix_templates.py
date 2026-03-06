import os
import re

base_dir = r"f:\Homemade pickles\project\templates"
files = ["home.html", "veg_pickles.html", "non_veg_pickles.html", "snacks.html"]

for file in files:
    path = os.path.join(base_dir, file)
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # Step 1: Remove the bad <a> tag wrapping
    content = content.replace(
        '<a href="{{ url_for(\'product_detail\', product_id=product.product_id) }}" style="text-decoration: none; color: inherit; display: block;">\n                    <div class="product-img-container">',
        '<div class="product-img-container">'
    )
    
    # Step 2: Remove the bad </a> that was placed after product-desc
    content = content.replace(
        '</a>\n                    <div class="product-meta">',
        '<div class="product-meta">'
    )
    
    # Now the file is somewhat back to normal, but with the updated quantity and form tag.
    # Let's cleanly inject the link around the image and the title.
    
    # Wrap product-img-container
    content = content.replace(
        '<div class="product-img-container">',
        '<a href="{{ url_for(\'product_detail\', product_id=product.product_id) }}" style="color: inherit; text-decoration: none; display: block;">\n                <div class="product-img-container">'
    )
    # the closing </a> for img-container goes before <div class="product-details">
    content = content.replace(
        '</div>\n                <div class="product-details">',
        '</div>\n                </a>\n                <div class="product-details">'
    )
    # if it has spaces format differences
    content = content.replace(
        '</div>\n            <div class="product-details">',
        '</div>\n            </a>\n            <div class="product-details">'
    )

    # Wrap product-title
    content = content.replace(
        '<h3 class="product-title">{{ product.name }}</h3>',
        '<a href="{{ url_for(\'product_detail\', product_id=product.product_id) }}" style="color: inherit; text-decoration: none;"><h3 class="product-title">{{ product.name }}</h3></a>'
    )

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
        
print("Fixed template HTML.")
