# Batch Mode and Drug Comparison tabs implementation
# This file will be inserted into app.py after tab3

BATCH_MODE_TAB = '''
        # Tab 4: Batch Mode
        with tab4:
            st.subheader("📦 Batch Prediction Mode")
            st.markdown("Upload a CSV file with drug names to get predictions for multiple drugs at once.")
            
            # File uploader
            uploaded_file = st.file_uploader(
                "Upload CSV file",
                type=['csv'],
                help="CSV should have a column named 'drug_name' with one drug per row"
            )
            
            if uploaded_file is not None:
                try:
                    # Read uploaded file
                    drugs_df = pd.read_csv(uploaded_file)
                    
                    # Check for required column
                    if 'drug_name' not in drugs_df.columns:
                        st.error("❌ CSV must have a 'drug_name' column")
                    else:
                        drug_list = drugs_df['drug_name'].dropna().tolist()
                        st.success(f"✅ Found {len(drug_list)} drugs to process")
                        
                        # Show preview
                        with st.expander("Preview uploaded drugs"):
                            st.dataframe(drugs_df.head(10))
                        
                        # Batch prediction settings
                        batch_top_k = st.slider(
                            "Predictions per drug",
                            min_value=3,
                            max_value=15,
                            value=5,
                            key="batch_top_k"
                        )
                        
                        if st.button("🚀 Run Batch Prediction", use_container_width=True):
                            # Progress bar
                            progress_bar = st.progress(0)
                            status_text = st.empty()
                            
                            def update_progress(current, total):
                                progress = current / total
                                progress_bar.progress(progress)
                                status_text.text(f"Processing: {current}/{total} drugs ({progress:.0%})")
                            
                            with st.spinner("Running batch predictions..."):
                                batch_results, error = batch_predict(
                                    drug_list, 
                                    top_k=batch_top_k,
                                    progress_callback=update_progress
                                )
                            
                            if error:
                                st.error(f"❌ {error}")
                            else:
                                st.success(f"✅ Completed! Generated {len(batch_results)} predictions")
                                
                                # Show summary statistics
                                st.markdown("### 📊 Summary Statistics")
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.metric("Total Predictions", len(batch_results))
                                with col2:
                                    avg_confidence = batch_results['normalized_score'].mean()
                                    st.metric("Avg Confidence", f"{avg_confidence:.1%}")
                                with col3:
                                    high_conf = (batch_results['normalized_score'] > 0.7).sum()
                                    st.metric("High Confidence", high_conf)
                                
                                st.markdown("---")
                                
                                # Export buttons for batch results
                                col_b1, col_b2 = st.columns([1, 1])
                                with col_b1:
                                    batch_csv = export_to_csv(batch_results)
                                    st.download_button(
                                        "📥 Download Batch Results (CSV)",
                                        batch_csv,
                                        "batch_predictions.csv",
                                        mime="text/csv",
                                        use_container_width=True
                                    )
                                with col_b2:
                                    batch_excel = export_to_excel(batch_results, "Batch Predictions")
                                    st.download_button(
                                        "📥 Download Batch Results (Excel)",
                                        batch_excel,
                                        "batch_predictions.xlsx",
                                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                        use_container_width=True
                                    )
                                
                                # Display results
                 st.markdown("### 📋 Results")
                                st.dataframe(
                                    batch_results[['drug', 'disease', 'normalized_score', 'confidence']].head(50),
                                    use_container_width=True,
                                    height=400
                                )
                                
                except Exception as e:
                    st.error(f"❌ Error reading file: {str(e)}")
            else:
                # Show example CSV format
                st.info("💡 **Tip:** Your CSV should look like this:")
                example_df = pd.DataFrame({
                    'drug_name': ['Metformin', 'Aspirin', 'Ibuprofen', 'Sildenafil']
                })
                st.dataframe(example_df, use_container_width=True)
                
                # Provide example CSV download
                example_csv = export_to_csv(example_df)
                st.download_button(
                    "📄 Download Example CSV",
                    example_csv,
                    "example_drugs.csv",
                    mime="text/csv"
                )
'''

COMPARE_DRUGS_TAB = '''
        # Tab 5: Compare Drugs
        with tab5:
            st.subheader("🔄 Compare Multiple Drugs")
            st.markdown("Compare predictions for 2-5 drugs side-by-side to find common and unique diseases.")
            
            # Multi-select for drugs
            compare_drugs_list = st.multiselect(
                "Select drugs to compare (2-5)",
                options=["Metformin", "Aspirin", "Ibuprofen", "Sildenafil", "Thalidomide", 
                        "Warfarin", "Atorvastatin", "Lisinopril"],
                default=["Metformin", "Aspirin"],
                help="Select between 2 and 5 drugs to compare",
                key="compare_drugs_select"
            )
            
            # Allow custom drug input
            custom_drug = st.text_input("Or add custom drug:", key="custom_compare_drug")
            if custom_drug and st.button("➕ Add to comparison"):
                if custom_drug not in compare_drugs_list:
                    compare_drugs_list.append(custom_drug)
            
            compare_top_k = st.slider(
                "Diseases per drug",
                min_value=5,
                max_value=20,
                value=10,
                key="compare_top_k"
            )
            
            if len(compare_drugs_list) >= 2 and st.button("🔍 Compare Drugs", use_container_width=True):
                with st.spinner("Comparing drugs..."):
                    comparison, error = compare_drugs(compare_drugs_list, top_k=compare_top_k)
                
                if error:
                    st.error(f"❌ {error}")
                else:
                    # Display comparison results
                    st.success(f"✅ Compared {len(compare_drugs_list)} drugs")
                    
                    # Common diseases
                    st.markdown("### 🎯 Common Diseases")
                    if comparison['common_diseases']:
                        common_list = list(comparison['common_diseases'])
                        for disease in common_list[:10]:  # Show top 10
                            st.markdown(f"🟢 **{disease}**")
                    else:
                        st.info("No diseases common to all drugs")
                    
                    st.markdown("---")
                    
                    # Overlap matrix heatmap
                    st.markdown("### 📊 Overlap Matrix")
                    fig = go.Figure(data=go.Heatmap(
                        z=comparison['overlap_matrix'].values,
                        x=comparison['overlap_matrix'].columns,
                        y=comparison['overlap_matrix'].index,
                        colorscale='Teal',
                        text=comparison['overlap_matrix'].values,
                        texttemplate='%{text}',
                        textfont={"size": 14},
                        hovertemplate='%{y} & %{x}<br>Overlap: %{z}<extra></extra>'
                    ))
                    fig.update_layout(
                        title="Disease Overlap Between Drugs",
                        xaxis_title="Drug",
                        yaxis_title="Drug",
                        plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)',
                        font=dict(color='white'),
                        height=400
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
                    st.markdown("---")
                    
                    # Unique diseases for each drug
                    st.markdown("### 🔸 Unique Diseases")
                    for drug in compare_drugs_list:
                        unique = comparison['unique_diseases'][drug]
                        with st.expander(f"{drug} - {len(unique)} unique diseases"):
                            if unique:
                                for disease in list(unique)[:10]:  # Show top 10
                                    st.markdown(f"• {disease}")
                            else:
                                st.info("No unique diseases (all overlap with other drugs)")
                    
                    st.markdown("---")
                    
                    # Side-by-side results
                    st.markdown("### 📋 Side-by-Side Results")
                    cols = st.columns(len(compare_drugs_list))
                    for idx, drug in enumerate(compare_drugs_list):
                        with cols[idx]:
                            st.markdown(f"**{drug}**")
                            result_df = comparison['results'][drug]
                            st.dataframe(
                                result_df[['disease', 'normalized_score']].head(5),
                                use_container_width=True,
                                height=200
                            )
'''
