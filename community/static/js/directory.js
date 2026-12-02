/**
 * ALUMNI CONNECT - DIRECTORY FETCH API SEARCH SCRIPT
 * Implements requirement 10.3: Asynchronous alumni directory search.
 * Filters dynamically without requiring full page reload.
 */

document.addEventListener('DOMContentLoaded', () => {
  const searchInput = document.getElementById('search-name');
  const deptSelect = document.getElementById('filter-department');
  const yearSelect = document.getElementById('filter-year');
  const professionInput = document.getElementById('filter-profession');
  const resetBtn = document.getElementById('btn-reset-filters');
  const resultsContainer = document.getElementById('directory-results');
  const resultsCount = document.getElementById('directory-count');
  const loadingIndicator = document.getElementById('search-loading');

  if (!resultsContainer) return;

  let debounceTimer;

  function performSearch() {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => {
      fetchFilteredAlumni();
    }, 250);
  }

  async function fetchFilteredAlumni() {
    if (loadingIndicator) loadingIndicator.style.display = 'block';

    const params = new URLSearchParams();
    if (searchInput && searchInput.value.trim()) params.append('name', searchInput.value.trim());
    if (deptSelect && deptSelect.value) params.append('department', deptSelect.value);
    if (yearSelect && yearSelect.value) params.append('year', yearSelect.value);
    if (professionInput && professionInput.value.trim()) params.append('profession', professionInput.value.trim());

    try {
      const response = await fetch(`/api/directory/search/?${params.toString()}`, {
        headers: {
          'X-Requested-With': 'XMLHttpRequest',
          'Accept': 'application/json'
        }
      });

      if (!response.ok) {
        throw new Error('Failed to fetch alumni directory records.');
      }

      const data = await response.json();
      renderAlumniList(data.alumni);
      if (resultsCount) {
        resultsCount.textContent = `${data.count} Alumni Found`;
      }
    } catch (err) {
      console.error('Fetch error:', err);
      resultsContainer.innerHTML = `
        <div style="grid-column: 1 / -1; text-align: center; padding: 2rem; background: #fff; border-radius: 8px;">
          <p style="color: #EF4444; font-weight: 600;">Unable to load directory records at this time.</p>
          <p style="font-size: 0.85rem; color: #64748B;">Please refresh the page or try again.</p>
        </div>
      `;
    } finally {
      if (loadingIndicator) loadingIndicator.style.display = 'none';
    }
  }

  function renderAlumniList(alumniList) {
    if (!alumniList || alumniList.length === 0) {
      resultsContainer.innerHTML = `
        <div style="grid-column: 1 / -1; text-align: center; padding: 3rem 1rem; background: #fff; border-radius: 10px; border: 1px dashed #CBD5E1;">
          <h3 style="color: #142D4B; font-family: 'Playfair Display', serif; margin-bottom: 0.5rem;">No matching alumni found</h3>
          <p style="color: #64748B; font-size: 0.9rem;">Try adjusting your search criteria, clearing the department filter, or searching a different term.</p>
        </div>
      `;
      return;
    }

    const cardsHtml = alumniList.map(al => {
      const initials = al.name ? al.name.split(' ').map(n => n[0]).join('').substring(0, 2).toUpperCase() : 'AL';
      const avatarHtml = al.photo_url 
        ? `<img src="${al.photo_url}" alt="${al.name}" style="width: 100%; height: 100%; object-fit: cover;">`
        : `<span style="font-size: 1.5rem; font-weight: 700; color: #D5AD61;">${initials}</span>`;

      let mentorshipBtn = '';
      if (al.can_request_mentorship) {
        if (al.mentorship_status === 'accepted') {
          mentorshipBtn = `
            <span class="status-badge status-accepted" style="width: 100%; text-align: center; display: block; padding: 0.5rem 0.75rem; margin-top: 1rem; border-radius: 6px; font-weight: 600; font-size: 0.85rem;">
              ✓ Mentorship Accepted
            </span>`;
        } else if (al.mentorship_status === 'pending') {
          mentorshipBtn = `
            <span class="status-badge status-pending" style="width: 100%; text-align: center; display: block; padding: 0.5rem 0.75rem; margin-top: 1rem; border-radius: 6px; font-weight: 600; font-size: 0.85rem;">
              ⏳ Request Pending
            </span>`;
        } else {
          mentorshipBtn = `
            <a href="/mentorship/request/${al.id}/" class="btn btn-primary btn-sm" style="margin-top: 1rem; width: 100%;">
              🤝 Request Mentorship
            </a>`;
        }
      }

      return `
        <div class="card" style="display: flex; flex-direction: column; justify-content: space-between;">
          <div>
            <div style="display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem;">
              <div style="width: 60px; height: 60px; border-radius: 50%; background: #142D4B; overflow: hidden; display: flex; align-items: center; justify-content: center; flex-shrink: 0; border: 2px solid #D5AD61;">
                ${avatarHtml}
              </div>
              <div>
                <h3 style="font-family: 'Playfair Display', serif; color: #142D4B; font-size: 1.15rem; margin-bottom: 0.2rem;">${al.name}</h3>
                <p style="font-size: 0.85rem; font-weight: 600; color: #1E3E66;">${al.current_job}</p>
                <p style="font-size: 0.78rem; color: #64748B;">${al.company}</p>
              </div>
            </div>

            <div style="font-size: 0.85rem; border-top: 1px solid #E2E8F0; padding-top: 0.75rem; margin-bottom: 0.75rem;">
              <p><strong>Department:</strong> ${al.department}</p>
              <p><strong>Graduation Year:</strong> Class of ${al.graduation_year}</p>
              ${al.skills ? `<p style="margin-top: 0.35rem;"><strong>Skills:</strong> <span style="background: #E2E8F0; padding: 2px 6px; border-radius: 4px; font-size: 0.78rem;">${al.skills}</span></p>` : ''}
              ${al.experience ? `<p style="margin-top: 0.5rem; color: #475569; font-size: 0.82rem; font-style: italic;">"${al.experience}"</p>` : ''}
            </div>
          </div>

          <div>
            ${mentorshipBtn}
          </div>
        </div>
      `;
    }).join('');

    resultsContainer.innerHTML = cardsHtml;
  }

  // Event Listeners
  if (searchInput) searchInput.addEventListener('input', performSearch);
  if (deptSelect) deptSelect.addEventListener('change', performSearch);
  if (yearSelect) yearSelect.addEventListener('change', performSearch);
  if (professionInput) professionInput.addEventListener('input', performSearch);

  if (resetBtn) {
    resetBtn.addEventListener('click', (e) => {
      e.preventDefault();
      if (searchInput) searchInput.value = '';
      if (deptSelect) deptSelect.value = '';
      if (yearSelect) yearSelect.value = '';
      if (professionInput) professionInput.value = '';
      performSearch();
    });
  }
});
