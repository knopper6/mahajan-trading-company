<section class="hero showroom">
  <div>
    <small>Established in 1981 · Ghaziabad, India</small>
    <h1>Sandpaper &amp; <span>Industrial Abrasives</span> Supplier in India</h1>
    <p>We supply waterproof sheets for body shops, cloth rolls for workshops and wide belts for plywood mills. Wholesale and retail orders across India.</p>
    <div class="hero__actions">
      <a class="btn" href="#quick-inquiry">Get Wholesale Prices</a>
      <a class="btn outline" href="#range">Explore Products ↓</a>
    </div>
    <a class="jump" href="#grit-finder">Already know your grit? <b>Find a match →</b></a>
  </div>
  {showcase}
</section>

<div class="credentials">
  <div><small>Family business</small><strong>Since 1981</strong></div>
  <div><small>GST registered</small><strong>{gst}</strong></div>
  <div><small>MSME registered</small><strong>{udyam}</strong></div>
  <div><small>Pan-India supply</small><strong>From Sahibabad, UP</strong></div>
</div>

<section id="range">
  <div class="chapter">
    <div><small>01 / Product directory</small><h2>Browse the abrasives range</h2></div>
    {download}
  </div>
  <div class="families">{directory}</div>
  <a class="jump" href="/catalog#spec-sheet">Compare all formats, backings and grades →</a>
</section>

<section class="panel" id="grit-finder">
  <small>02 / Product finder</small><h2>Find a grit for your application</h2>
  <p>Enter a grade such as P1000 or combine it with a material, backing or product type. Higher P numbers mean finer grains.</p>
  {finder}<div id="results"></div>
</section>

<section class="workshop">
  <div class="chapter">
    <div><small>03 / Workshop guide</small><h2>What are you working on?</h2></div>
    <a href="/grit-guide">Read the grit guide →</a>
  </div>
  <div class="jobs">{jobs}</div>
  <p>Use these ranges as a starting point. Test a small area and follow the coating and machine manufacturers’ guidance.</p>
  <details><summary>More industries and specialist applications</summary><div class="links">{industries}</div></details>
</section>

<section class="measure">
  <div><small>04 / Ordering by size</small><h2>Match the abrasive to your machine</h2>
    <p>Two discs of the same diameter can have different hole patterns. A belt needs its full loop length. Check the markings on the back of your existing abrasive before requesting a price.</p>
    <a href="/catalog#technical-diagrams">View the full technical drawings →</a>
  </div>
  <fieldset>
    <legend>Choose a format for measuring instructions</legend>
    <input type="radio" name="size-guide" id="disc-guide" checked><label for="disc-guide">Disc</label>
    <input type="radio" name="size-guide" id="belt-guide"><label for="belt-guide">Belt</label>
    <input type="radio" name="size-guide" id="roll-guide"><label for="roll-guide">Roll</label>
    <div class="diagram disc">
      <svg viewBox="0 0 350 155" aria-hidden="true">
        <circle cx="107" cy="76" r="60" fill="#e4d8c6"/>
        <g fill="#faf7f0">
          <circle cx="107" cy="36" r="5"/><circle cx="107" cy="116" r="5"/>
          <circle cx="67" cy="76" r="5"/><circle cx="147" cy="76" r="5"/>
          <circle cx="79" cy="48" r="5"/><circle cx="135" cy="48" r="5"/>
          <circle cx="79" cy="104" r="5"/><circle cx="135" cy="104" r="5"/>
        </g>
        <path d="M47 76H167M107 16V136" stroke-dasharray="5 4"/>
        <path class="ruler" d="M47 76V10M167 76V10M47 13H167m-6-3 6 3-6 3M53 10l-6 3 6 3M135 48l32-15h22M155 112l19 14h15"/>
        <text x="195" y="38">Hole pattern</text><text x="195" y="131">Diameter</text>
      </svg>
      <h3>Diameter and hole pattern</h3>
      <p>Measure across the centre. Count the dust extraction holes and specify hook-and-loop or adhesive backing. Our orbital disc range includes 5, 6 and 8-inch sizes. Confirm the hole pattern for your pad.</p>
      <a href="{disc_url}">Check sanding disc formats →</a>
    </div>
    <div class="diagram belt">
      <svg viewBox="0 0 350 155" aria-hidden="true">
        <path fill="#e4d8c6" d="M55 32h153a24 24 0 0 1 0 48H55a24 24 0 0 1 0-48Z"/>
        <path fill="#ccaf94" d="M31 56v35a24 24 0 0 0 24 24h153a24 24 0 0 0 24-24V56a24 24 0 0 1-24 24H55a24 24 0 0 1-24-24Z"/>
        <path d="M34 68Q39 57 55 57H208Q224 57 229 68M164 80l-18 35"/>
        <path class="ruler" stroke-dasharray="6 3" d="M55 23h153a33 33 0 0 1 0 66H55a33 33 0 0 1 0-66Z"/>
        <path class="ruler" d="M55 80H18m37 35H18m4-35v35m-3-30 3-5 3 5m-6 25 3 5 3-5M208 23h39M155 98l26 39h60"/>
        <text x="250" y="28">Loop</text><text x="13" y="135">Width</text><text x="246" y="141">Joint</text>
      </svg>
      <h3>Width × full loop length</h3>
      <p>Measure the width across the belt. Mark the back, then roll the belt through one full turn along a tape measure. Ask about custom lengths and wide belts up to 1,350 mm. Include the joint type if known.</p>
      <a href="{belt_url}">Compare belt backings →</a>
    </div>
    <div class="diagram roll">
      <svg viewBox="0 0 350 155" aria-hidden="true">
        <path fill="#ccaf94" d="M69 21l68 24a36 36 0 1 0-24 68L45 89A36 36 0 1 1 69 21Z"/>
        <circle cx="125" cy="79" r="36" fill="#e4d8c6"/><circle cx="125" cy="79" r="14" fill="#faf7f0"/>
        <path fill="#ccaf94" d="M113 113H298l-65-24h-73q-10 32-47 24Z"/>
        <path class="ruler" d="M79 10l68 24m-65-29-6 12m75 10-6 14M119 128h179m-179-5v10m179-10v10"/>
        <text x="156" y="37">Width</text><text x="147" y="147">Roll length</text>
      </svg>
      <h3>Roll width and length</h3>
      <p>Measure the strip from edge to edge in millimetres. Give the length per roll in metres, the number of rolls and the grit. Our coated cloth rolls range from 25 to 1,350 mm wide. Confirm the width for your grit.</p>
      <a href="{roll_url}">See abrasive cloth rolls →</a>
    </div>
  </fieldset>
</section>

<section class="heritage" id="about-mahajan-traders">
  <div class="year" aria-hidden="true">1981</div>
  <div>
    <small>05 / Mahajan Traders</small>
    <h2>Two generations in the abrasives trade</h2>
    <p>Late Shri Sharad Mahajan founded Mahajan Traders in 1981. Today his daughter, Bhavika Mahajan, runs the business from Sahibabad in Ghaziabad, Uttar Pradesh.</p>
    <h3>Why order from Mahajan Traders?</h3>
    <ul>
      <li><b>For workshop repairs</b> — ask for assorted sheets across several grit sizes.</li>
      <li><b>For production lines</b> — specify belt lengths, roll widths and disc hole patterns to match your machines.</li>
      <li><b>For hardware dealers</b> — send a list by grade and pack size for a wholesale quote on rolls and cartons.</li>
    </ul>
    <a href="/contact">Registered address and business details →</a>
  </div>
</section>

<section>
  <small>06 / Dispatch from Ghaziabad</small><h2>Supply across India</h2>
  <div class="grid destinations">
    <div><h3>Delhi NCR</h3><p>For workshops and trade counters in Ghaziabad, Noida, Delhi and Faridabad, share your delivery locality and PIN code with your order list.</p><a href="#quick-inquiry">Request a local quote →</a></div>
    <div><h3>Punjab</h3><p>Ordering for a tool or fabrication unit in Ludhiana or Jalandhar? Include the metal, machine size and finish you need.</p><a href="/punjab">Explore supply to Punjab →</a></div>
    <div><h3>Jammu &amp; Kashmir</h3><p>For woodcraft in Srinagar or automotive refinishing in Jammu, tell us the sanding stage and list quantities by grit.</p><a href="/jammu-kashmir">Explore supply to J&amp;K →</a></div>
  </div>
</section>
{quoteform}
<section>{faq}</section>
