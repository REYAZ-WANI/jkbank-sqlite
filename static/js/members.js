<script>
    // Function to render ONLY required member fields (NO EXTRA / NO QUERY)
    function renderMemberDetails(memberData) {
        const tableBody = document.getElementById('memberTableBody');
        tableBody.innerHTML = '';

        // Strict field mapping (ONLY these will be shown)
        const fieldMapping = [
            { key: 'MEMBER_NO', label: 'MEMBER NO', icon: '🎫' },
            { key: 'FPP_NO', label: 'FPP NO', icon: '📋' },
            { key: 'CODE', label: 'CODE NO', icon: '🔢' },
            { key: 'NAME', label: 'NAME', icon: '👤' },
            { key: 'ADDRESS', label: 'ADDRESS', icon: '🏠' },
            { key: 'CELL_NO', label: 'CELL NO', icon: '📱' },
            { key: 'MOBILE', label: 'MOBILE', icon: '📞' },
            { key: 'EMAIL', label: 'EMAIL', icon: '✉️' },
            { key: 'DOB', label: 'DATE OF BIRTH', icon: '🎂' },
            { key: 'RETIREMENT_DATE', label: 'RETIREMENT DATE', icon: '📆' },
            { key: 'SPOUSE_NAME', label: 'SPOUSE NAME', icon: '💑' },
            { key: 'NOMINEE', label: 'NOMINEE', icon: '📝' },
            { key: 'BANK_ACCOUNT', label: 'BANK ACCOUNT', icon: '🏦' },
            { key: 'BRANCH', label: 'BRANCH', icon: '🏛️' },
            { key: 'PENSION_AMOUNT', label: 'PENSION AMOUNT', icon: '💰' },
            { key: 'FATHER_NAME', label: 'FATHER NAME', icon: '👨' },
            { key: 'JOINING_DATE', label: 'JOINING DATE', icon: '📅' },
            { key: 'DESIGNATION', label: 'DESIGNATION', icon: '💼' },
            { key: 'PENSIONER_TYPE', label: 'PENSIONER TYPE', icon: '📌' }
        ];

        fieldMapping.forEach(map => {
            let value = null;

            // Try multiple formats (important)
            if (memberData[map.key]) {
                value = memberData[map.key];
            } else if (memberData[map.key.toLowerCase()]) {
                value = memberData[map.key.toLowerCase()];
            } else if (memberData[map.key.toUpperCase()]) {
                value = memberData[map.key.toUpperCase()];
            }

            // Handle MOBILE / CELL duplication
            if (!value && map.key === 'CELL_NO') {
                value = memberData.cell_no || memberData.mobile || '';
            }
            if (!value && map.key === 'MOBILE') {
                value = memberData.mobile || memberData.cell_no || '';
            }

            // Handle CODE
            if (!value && map.key === 'CODE') {
                value = memberData.code || '';
            }

            // Skip empty values
            if (!value || value === '' || value === 'N/A') return;

            const row = document.createElement('tr');
            const labelCell = document.createElement('td');
            const valueCell = document.createElement('td');

            labelCell.innerHTML = `${map.icon} ${map.label}`;
            valueCell.textContent = value;

            row.appendChild(labelCell);
            row.appendChild(valueCell);
            tableBody.appendChild(row);
        });

        // If nothing displayed
        if (tableBody.children.length === 0) {
            const row = document.createElement('tr');
            const cell = document.createElement('td');
            cell.colSpan = 2;
            cell.textContent = 'No detailed information available.';
            cell.style.textAlign = 'center';
            cell.style.color = '#FFD700';
            row.appendChild(cell);
            tableBody.appendChild(row);
        }
    }

    function searchMember() {
        const query = document.getElementById('searchInput').value.trim();

        if (!query) {
            alert('⚠️ Please enter a code number or name');
            return;
        }

        // UI Reset
        document.getElementById('loading').style.display = 'block';
        document.getElementById('result').style.display = 'none';
        document.getElementById('notFound').style.display = 'none';
        document.getElementById('error').style.display = 'none';

        fetch(`/search?query=${encodeURIComponent(query)}`)
            .then(response => response.json())
            .then(data => {
                document.getElementById('loading').style.display = 'none';

                if (data.status === 'found') {

                    // Clean object (NO query / no extra fields)
                    const member = {
                        MEMBER_NO: data.member_no || '',
                        FPP_NO: data.fpp_no || '',
                        CODE: data.code || '',
                        NAME: data.name || '',
                        ADDRESS: data.address || '',
                        CELL_NO: data.cell_no || '',
                        MOBILE: data.mobile || '',
                        EMAIL: data.email || '',
                        DOB: data.dob || '',
                        RETIREMENT_DATE: data.retirement_date || '',
                        SPOUSE_NAME: data.spouse_name || '',
                        NOMINEE: data.nominee || '',
                        BANK_ACCOUNT: data.bank_account || '',
                        BRANCH: data.branch || '',
                        PENSION_AMOUNT: data.pension_amount || '',
                        FATHER_NAME: data.father_name || '',
                        JOINING_DATE: data.joining_date || '',
                        DESIGNATION: data.designation || '',
                        PENSIONER_TYPE: data.pensioner_type || ''
                    };

                    // Render table
                    renderMemberDetails(member);

                    // Handle Photo
                    if (data.photo) {
                        document.getElementById('memberPhoto').src = data.photo;
                        document.getElementById('memberPhoto').style.display = 'block';
                        document.getElementById('noPhoto').style.display = 'none';
                    } else {
                        document.getElementById('memberPhoto').style.display = 'none';
                        document.getElementById('noPhoto').style.display = 'flex';
                    }

                    document.getElementById('result').style.display = 'block';

                } else if (data.status === 'not found') {
                    document.getElementById('notFound').style.display = 'block';
                } else {
                    document.getElementById('error').textContent = data.message || 'Error occurred';
                    document.getElementById('error').style.display = 'block';
                }
            })
            .catch(error => {
                document.getElementById('loading').style.display = 'none';
                document.getElementById('error').textContent = 'Server error. Please try again.';
                document.getElementById('error').style.display = 'block';
            });
    }

    // Enter key support
    document.getElementById('searchInput').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            searchMember();
        }
    });
</script>