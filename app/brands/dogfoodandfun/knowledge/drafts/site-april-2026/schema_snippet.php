<?php
// Article + Recipe schema for dogfoodandfun.com
// Add via Code Snippets plugin → run on front end

add_action('wp_head', function() {
    if (!is_singular('post')) return;
    global $post;

    $recipe_ids = [3381, 3331, 3323, 3321, 3317]; // recipe posts
    $author_name  = 'Gil Cohen';
    $site_name    = 'Dog Food & Fun';
    $site_url     = 'https://dogfoodandfun.com';
    $logo_url     = 'https://dogfoodandfun.com/wp-content/uploads/2024/11/dff-logo.png';

    $post_url     = get_permalink($post->ID);
    $post_title   = get_the_title($post->ID);
    $post_date    = get_the_date('c', $post->ID);
    $post_modified= get_the_modified_date('c', $post->ID);
    $post_excerpt = wp_strip_all_tags(get_the_excerpt($post->ID));
    $thumbnail    = get_the_post_thumbnail_url($post->ID, 'large') ?: $logo_url;

    // Article schema for all posts
    $article_schema = [
        '@context'         => 'https://schema.org',
        '@type'            => 'Article',
        'headline'         => $post_title,
        'description'      => $post_excerpt,
        'url'              => $post_url,
        'datePublished'    => $post_date,
        'dateModified'     => $post_modified,
        'image'            => $thumbnail,
        'author'           => [
            '@type' => 'Person',
            'name'  => $author_name,
            'url'   => $site_url . '/about/',
        ],
        'publisher'        => [
            '@type' => 'Organization',
            'name'  => $site_name,
            'url'   => $site_url,
            'logo'  => ['@type' => 'ImageObject', 'url' => $logo_url],
        ],
        'mainEntityOfPage' => ['@type' => 'WebPage', '@id' => $post_url],
    ];

    echo '<script type="application/ld+json">' . wp_json_encode($article_schema) . '</script>' . "\n";

    // Recipe schema for recipe posts only
    if (in_array($post->ID, $recipe_ids)) {
        $recipe_schema = [
            '@context'     => 'https://schema.org',
            '@type'        => 'Recipe',
            'name'         => $post_title,
            'description'  => $post_excerpt,
            'url'          => $post_url,
            'image'        => $thumbnail,
            'author'       => ['@type' => 'Person', 'name' => $author_name],
            'datePublished'=> $post_date,
            'recipeCategory'  => 'Dog Treat',
            'suitableForDiet' => 'https://schema.org/GlutenFreeDiet',
            'keywords'     => 'dog safe recipe, homemade dog food, ' . strtolower($post_title),
        ];
        echo '<script type="application/ld+json">' . wp_json_encode($recipe_schema) . '</script>' . "\n";
    }
});
