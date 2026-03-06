import os

files = ['home.html', 'veg_pickles.html', 'non_veg_pickles.html', 'snacks.html']

for file in files:
    path = os.path.join(r'f:\Homemade pickles\project\templates', file)
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    content = content.replace(
        '<div class="product-img-container">',
        '''<a href="{{ url_for('product_detail', product_id=product.product_id) }}" style="text-decoration: none; color: inherit; display: block;">
                    <div class="product-img-container">'''
    )
    
    content = content.replace(
        '<div class="product-meta">',
        '''</a>
                    <div class="product-meta">'''
    )
    
    content = content.replace(
        '<input type="hidden" name="quantity" value="1">',
        '''<input type="number" name="quantity" min="1" value="1" style="width: 60px; padding: 0.5rem; border: 1px solid #d6d3d1; border-radius: var(--radius-sm);">'''
    )
    
    content = content.replace(
        'class="add-to-cart-form">',
        '''class="add-to-cart-form" style="display: flex; gap: 0.5rem; align-items: center;">'''
    )

    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

print("Templates updated successfully.")
