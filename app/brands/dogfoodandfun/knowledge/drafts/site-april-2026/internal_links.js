// Internal linking implementation for dogfoodandfun.com
// Appends a "Related Reading" section to each post
// Run in WP admin browser console while logged in

(async () => {
  const nonce = window.wpApiSettings?.nonce;
  if (!nonce) { console.error('Not logged in!'); return; }
  const base = '/wp-json/wp/v2';

  const linkMap = [
    { from: 3381, links: [{ slug: 'dog-safe-sweet-potato-fries-recipe', anchor: 'Dog-Safe Sweet Potato Fries' }, { slug: 'dog-safe-turkey-meatballs-recipe', anchor: 'Turkey Meatballs Training Treats' }, { slug: 'smart-dog-food-costs', anchor: 'Homemade vs Commercial Dog Food Cost' }] },
    { from: 3331, links: [{ slug: 'canned-pumpkin-dogs-guide', anchor: 'Canned Pumpkin for Dogs: Full Guide' }, { slug: 'dog-safe-carrot-cake-recipe', anchor: 'Dog-Safe Carrot Cake Recipe' }, { slug: 'nallas-floppy-ear-care', anchor: 'Floppy Ear Care at Home' }] },
    { from: 3323, links: [{ slug: 'dog-safe-turkey-meatballs-recipe', anchor: 'Turkey Meatballs for Training' }, { slug: 'dog-safe-pumpkin-soup-recipe', anchor: 'Dog-Safe Pumpkin Soup' }, { slug: 'grain-free-dcm-taurine-truth', anchor: 'Grain-Free Dog Food & DCM: The Truth' }] },
    { from: 3321, links: [{ slug: 'engineer-teach-dog-place', anchor: 'Teach the Place Command' }, { slug: 'master-leave-it-city-dogs', anchor: 'Leave It Training for City Dogs' }, { slug: 'dog-safe-carrot-cake-recipe', anchor: 'More Homemade Dog Treats' }] },
    { from: 3317, links: [{ slug: 'grain-free-dcm-taurine-truth', anchor: 'Grain-Free Dog Food & Heart Health' }, { slug: 'nallas-floppy-ear-care', anchor: 'Ear & Coat Health Tips' }, { slug: 'chafe-free-leash-running-2026', anchor: 'Best Hands-Free Leashes for Running' }] },
    { from: 3308, links: [{ slug: 'dog-safe-pumpkin-soup-recipe', anchor: 'Dog-Safe Pumpkin Soup Recipe' }, { slug: 'grain-free-dcm-taurine-truth', anchor: 'What Else to Watch in Your Dog\'s Diet' }, { slug: 'smart-dog-food-costs', anchor: 'Smart Dog Food Cost Comparison' }] },
    { from: 3204, links: [{ slug: 'smart-dog-food-costs', anchor: 'Real Cost of Premium Dog Food' }, { slug: 'dog-safe-grilled-salmon-with-vegetables-recipe', anchor: 'Salmon: A Taurine-Rich Meal Option' }, { slug: 'canned-pumpkin-dogs-guide', anchor: 'Gut-Friendly Food Supplements' }] },
    { from: 3202, links: [{ slug: 'grain-free-dcm-taurine-truth', anchor: 'Grain-Free & DCM Risks Explained' }, { slug: 'dog-safe-turkey-meatballs-recipe', anchor: 'Homemade High-Protein Treats' }, { slug: 'canned-pumpkin-dogs-guide', anchor: 'Affordable Digestive Supplements' }] },
    { from: 3402, links: [{ slug: 'master-leave-it-city-dogs', anchor: 'Leave It Command for City Dogs' }, { slug: 'dog-gps-tracker-comparison', anchor: 'GPS Tracker as a Safety Backup' }, { slug: 'dog-safe-turkey-meatballs-recipe', anchor: 'High-Value Recall Treats Recipe' }] },
    { from: 3294, links: [{ slug: 'emergency-recall-whistle-protocol', anchor: 'Emergency Recall Whistle Protocol' }, { slug: 'master-leave-it-city-dogs', anchor: 'Leave It as a Foundation Skill' }, { slug: 'dog-safe-turkey-meatballs-recipe', anchor: 'Best Training Treats Recipe' }] },
    { from: 3200, links: [{ slug: 'emergency-recall-whistle-protocol', anchor: 'Emergency Recall Protocol' }, { slug: 'engineer-teach-dog-place', anchor: 'Place Command Guide' }, { slug: 'dog-gps-tracker-comparison', anchor: 'GPS Tracker for City Dogs' }] },
    { from: 3198, links: [{ slug: 'dog-cooling-vest-review-engineer', anchor: 'Dog Cooling Vest for Summer Runs' }, { slug: 'emergency-recall-whistle-protocol', anchor: 'Recall Training for Off-Leash Runs' }, { slug: 'dog-gps-tracker-comparison', anchor: 'GPS Tracker for Running Dogs' }] },
    { from: 3193, links: [{ slug: 'dog-bath-anxiety-tips', anchor: 'Managing Dog Anxiety at Bath Time' }, { slug: 'dog-cooling-vest-review-engineer', anchor: 'Gear for Active Dogs' }, { slug: 'smart-dog-food-costs', anchor: 'Budgeting for Dog Supplies' }] },
    { from: 2977, links: [{ slug: 'chafe-free-leash-running-2026', anchor: 'Best Hands-Free Leash for Running' }, { slug: 'emergency-recall-whistle-protocol', anchor: 'Recall Training: Your First Safety Layer' }, { slug: 'master-leave-it-city-dogs', anchor: 'City Dog Safety Training' }] },
    { from: 2945, links: [{ slug: 'chafe-free-leash-running-2026', anchor: 'Best Hands-Free Leashes for Running' }, { slug: 'nallas-floppy-ear-care', anchor: 'Summer Ear Care for Dogs' }, { slug: 'dog-safe-grilled-salmon-with-vegetables-recipe', anchor: 'Cooling Foods for Hot Weather' }] },
    { from: 3195, links: [{ slug: 'dog-bath-anxiety-tips', anchor: 'Bath Time Tips for Anxious Dogs' }, { slug: 'dog-safe-grilled-salmon-with-vegetables-recipe', anchor: 'Omega-3s for Ear & Coat Health' }, { slug: 'dog-cooling-vest-review-engineer', anchor: 'Summer Care Essentials' }] },
    { from: 2523, links: [{ slug: 'nallas-floppy-ear-care', anchor: 'Ear Cleaning After Bath Time' }, { slug: 'decoding-durability-heavy-chewers', anchor: 'Calming Chew Toys for Anxious Dogs' }, { slug: 'master-leave-it-city-dogs', anchor: 'Desensitization Training Techniques' }] },
  ];

  function buildRelatedSection(links) {
    const items = links.map(l =>
      `<li><a href="https://dogfoodandfun.com/${l.slug}/" rel="follow">${l.anchor}</a></li>`
    ).join('\n');
    return `\n\n<hr/>\n<p><strong>Related Reading:</strong></p>\n<ul>\n${items}\n</ul>`;
  }

  let passed = 0, failed = 0, skipped = 0;

  for (const entry of linkMap) {
    // Fetch current post content
    const getRes = await fetch(`${base}/posts/${entry.from}?_fields=id,content`, {
      headers: { 'X-WP-Nonce': nonce }
    });
    if (!getRes.ok) { console.error(`FAIL fetch ${entry.from}`); failed++; continue; }
    const post = await getRes.json();
    const currentContent = post.content.raw || post.content.rendered || '';

    // Skip if already has Related Reading section
    if (currentContent.includes('Related Reading:')) {
      console.log(`SKIP ${entry.from} (already has related section)`);
      skipped++; continue;
    }

    const newContent = currentContent + buildRelatedSection(entry.links);

    const updateRes = await fetch(`${base}/posts/${entry.from}`, {
      method: 'POST',
      headers: { 'X-WP-Nonce': nonce, 'Content-Type': 'application/json' },
      body: JSON.stringify({ content: newContent })
    });

    if (updateRes.ok) {
      passed++;
      console.log(`OK ${entry.from}`);
    } else {
      failed++;
      console.error(`FAIL update ${entry.from} status=${updateRes.status}`);
    }
  }

  console.log(`\nDONE: ${passed} updated, ${skipped} skipped, ${failed} failed`);
})().catch(e => console.error('ERROR:', e));
